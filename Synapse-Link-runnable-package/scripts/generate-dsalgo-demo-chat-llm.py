#!/usr/bin/env python3
"""
Generate data-structure demo AI Chat conversations with direct LLM calls.

Default mode is dry-run: read real SQLite files/chunks, build prompts, and write
JSON preview. Add --call-llm to call the OpenAI-compatible API configured in
backend/.env. This script never writes ConversationSession/Message rows.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sqlite3
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


DEFAULT_INPUT_MD = "docs/数据结构AI长会话样例-全章节10篇.md"
DEFAULT_OUTPUT = "outputs/dsalgo_llm_demo_conversations_preview.json"


TOPIC_TERMS: dict[str, list[str]] = {
    "复杂度": ["复杂度", "递归", "Big-O", "log", "分治", "时间复杂度", "空间复杂度"],
    "栈": ["栈", "队列", "循环队列", "front", "rear", "括号匹配", "表达式", "BFS"],
    "KMP": ["KMP", "字符串", "串", "next", "lps", "模式串", "匹配", "前后缀"],
    "二叉树": ["二叉树", "遍历", "哈夫曼", "前序", "中序", "后序", "树", "TreeNode"],
    "图的存储": ["图", "DFS", "BFS", "邻接矩阵", "邻接表", "连通分量", "visited"],
    "最短路径": ["图", "最短路径", "Dijkstra", "Floyd", "Prim", "Kruskal", "dist", "最小生成树"],
    "查找": ["查找", "哈希", "散列", "AVL", "二叉搜索树", "BST", "冲突", "平衡"],
    "排序": ["排序", "快速排序", "归并排序", "堆排序", "插入排序", "稳定性", "复杂度"],
    "综合实验": ["实验", "调试", "代码", "测试用例", "边界", "指针", "段错误"],
    "考前": ["复盘", "考前", "知识点", "画像", "薄弱点", "错题", "总结"],
}


def load_env(path: Path) -> dict[str, str]:
    env: dict[str, str] = {}
    if not path.exists():
        return env
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
            value = value[1:-1]
        env[key.strip()] = value
    return env


def parse_sessions(path: Path) -> list[dict[str, Any]]:
    text = path.read_text(encoding="utf-8")
    headers = list(re.finditer(r"^#\s+(\d{2})｜(.+?)长会话\s*$", text, re.M))
    sessions: list[dict[str, Any]] = []
    for index, header in enumerate(headers):
        start = header.end()
        end = headers[index + 1].start() if index + 1 < len(headers) else len(text)
        body = text[start:end]
        title = f"{header.group(1)}｜{header.group(2).strip()}"
        session_title_match = re.search(r"建议 session title：`([^`]+)`", body)
        user_blocks = re.findall(
            r"\*\*用户\s+(\d+)\*\*\s*\n\n([\s\S]*?)(?=\n\*\*AI 回复\s+\1\*\*)",
            body,
        )
        turns = [{"index": int(turn), "user": content.strip()} for turn, content in user_blocks]
        sessions.append({
            "index": int(header.group(1)),
            "topic": header.group(2).strip(),
            "title": session_title_match.group(1) if session_title_match else title,
            "turns": turns,
        })
    return sessions


def connect_db(path: Path) -> sqlite3.Connection:
    if not path.exists():
        raise FileNotFoundError(f"SQLite DB not found: {path}")
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    return conn


def find_workspace(conn: sqlite3.Connection, username: str, workspace_keyword: str) -> dict[str, Any]:
    rows = conn.execute(
        """
        select w.id as workspaceId, w.name as workspaceName, w.userId, u.username
        from Workspace w
        join User u on u.id = w.userId
        where u.username = ? and w.name like ?
        order by w.updatedAt desc
        limit 1
        """,
        (username, f"%{workspace_keyword}%"),
    ).fetchall()
    if rows:
        return dict(rows[0])

    fallback = conn.execute(
        """
        select w.id as workspaceId, w.name as workspaceName, w.userId, u.username
        from Workspace w
        join User u on u.id = w.userId
        where w.name like ?
        order by w.updatedAt desc
        limit 1
        """,
        (f"%{workspace_keyword}%",),
    ).fetchall()
    if fallback:
        return dict(fallback[0])

    raise RuntimeError(f"No workspace found for username={username!r}, keyword={workspace_keyword!r}")


def chunk_rows(conn: sqlite3.Connection, workspace_id: str) -> list[dict[str, Any]]:
    rows = conn.execute(
        """
        select
          kc.id as chunkId,
          kc.chunkIndex,
          kc.text,
          kc.summary,
          kc.metadataJson as chunkMetadataJson,
          f.id as fileObjectId,
          f.name as fileName,
          f.path as filePath,
          f.extension,
          f.mimeType,
          f.ownerWorkbenchId
        from KnowledgeChunk kc
        join FileSystemObject f on f.id = kc.fileObjectId
        where kc.workspaceId = ?
          and f.nodeType = 'file'
        order by f.updatedAt desc, kc.chunkIndex asc
        """,
        (workspace_id,),
    ).fetchall()
    return [dict(row) for row in rows]


def topic_terms(topic: str, question: str) -> list[str]:
    terms: list[str] = []
    for key, values in TOPIC_TERMS.items():
        if key in topic or key in question:
            terms.extend(values)
    for token in re.findall(r"[A-Za-z][A-Za-z0-9_+-]{1,}|[\u4e00-\u9fff]{2,}", f"{topic} {question}"):
        if len(token) >= 2:
            terms.append(token)
    deduped: list[str] = []
    seen: set[str] = set()
    for term in terms:
        key = term.lower()
        if key not in seen:
            seen.add(key)
            deduped.append(term)
    return deduped[:36]


def score_chunk(row: dict[str, Any], terms: list[str]) -> float:
    haystack = f"{row.get('fileName','')} {row.get('filePath','')} {row.get('summary','')} {row.get('text','')}"
    haystack_lower = haystack.lower()
    score = 0.0
    for term in terms:
        term_lower = term.lower()
        if not term_lower:
            continue
        count = haystack_lower.count(term_lower)
        if count:
            score += min(count, 4) * (2.0 if len(term) >= 3 else 1.0)
            if term_lower in str(row.get("fileName", "")).lower():
                score += 4.0
            if term_lower in str(row.get("filePath", "")).lower():
                score += 2.0
    text_len = len(str(row.get("text") or ""))
    if text_len >= 120:
        score += 1.0
    if text_len >= 400:
        score += 0.8
    if str(row.get("extension") or "").lower() in {"md", "pdf", "cpp", "c", "h"}:
        score += 0.6
    return score


def select_evidence(chunks: list[dict[str, Any]], topic: str, question: str, limit: int) -> list[dict[str, Any]]:
    terms = topic_terms(topic, question)
    ranked = sorted(
        ((score_chunk(row, terms), row) for row in chunks),
        key=lambda item: item[0],
        reverse=True,
    )
    selected: list[dict[str, Any]] = []
    seen_files: set[str] = set()
    seen_text: set[str] = set()
    for score, row in ranked:
        if score <= 0:
            continue
        text = str(row.get("text") or "").strip()
        key = re.sub(r"\s+", " ", text)[:260]
        file_id = str(row.get("fileObjectId") or "")
        if key in seen_text:
            continue
        if len(selected) >= 2 and file_id in seen_files:
            continue
        selected.append({**row, "score": round(score, 3)})
        seen_files.add(file_id)
        seen_text.add(key)
        if len(selected) >= limit:
            break
    return selected


def clip(text: str, max_len: int) -> str:
    text = re.sub(r"\s+", " ", str(text or "")).strip()
    return text if len(text) <= max_len else text[:max_len] + "..."


def build_prompt(topic: str, history: list[dict[str, str]], question: str, evidence: list[dict[str, Any]]) -> list[dict[str, str]]:
    evidence_md = "\n\n".join(
        [
            "\n".join(
                [
                    f"[{idx}] {item.get('fileName')} ({item.get('filePath')})",
                    f"chunkId: {item.get('chunkId')} / chunkIndex: {item.get('chunkIndex')}",
                    f"摘要: {clip(str(item.get('summary') or ''), 220)}",
                    f"原文片段: {clip(str(item.get('text') or ''), 1200)}",
                ]
            )
            for idx, item in enumerate(evidence, start=1)
        ]
    )
    recent_history = history[-6:]
    messages = [
        {
            "role": "system",
            "content": (
                "你是数据结构课程学习工作台中的 AI 助教。请用简体中文回答。"
                "回答要像真实 LLM 会话：有 Markdown 小标题、列表、必要代码块或表格。"
                "篇幅由问题复杂度自然决定，避免模板化和空泛扩写。"
                "必须结合给定资料片段，能引用时用 [1]、[2] 标出依据。"
                "语气要像在连续辅导同一个学生，承接他前面的困惑。"
            ),
        }
    ]
    messages.extend(recent_history)
    messages.append(
        {
            "role": "user",
            "content": (
                f"当前专题：{topic}\n\n"
                f"学生本轮问题：{question}\n\n"
                "可用资料片段：\n"
                f"{evidence_md or '暂无直接匹配片段，请基于数据结构课程通用知识回答，并明确说明资料依据不足。'}\n\n"
                "请输出一段可以直接作为 assistant message.content 保存的 Markdown。"
            ),
        }
    )
    return messages


def build_batch_prompt(topic: str, title: str, turns: list[dict[str, Any]]) -> list[dict[str, str]]:
    turn_blocks = []
    for turn in turns:
        evidence_md = "\n\n".join(
            [
                "\n".join(
                    [
                        f"[{idx}] {item.get('fileName')} ({item.get('filePath')})",
                        f"chunkId: {item.get('chunkId')} / chunkIndex: {item.get('chunkIndex')}",
                        f"摘要: {clip(str(item.get('summary') or ''), 180)}",
                        f"原文片段: {clip(str(item.get('text') or ''), 850)}",
                    ]
                )
                for idx, item in enumerate(turn["evidence"], start=1)
            ]
        )
        turn_blocks.append(
            "\n".join(
                [
                    f"## Turn {turn['index']}",
                    f"输出 JSON 时本轮 turnIndex 必须写 {turn['index']}，不要重新从 1 编号。",
                    f"学生问题：{turn['user']}",
                    "资料片段：",
                    evidence_md or "暂无直接匹配片段。",
                ]
            )
        )
    return [
        {
            "role": "system",
            "content": (
                "你是数据结构课程学习工作台中的 AI 助教。请用简体中文回答。"
                "请模拟同一个学生在一个会话中连续追问，回答要能承接前后问题。"
                "每个回答使用自然的 Markdown，可包含小标题、列表、表格、公式或代码块。"
                "篇幅由问题复杂度自然决定，避免模板化、避免空泛扩写。"
                "必须结合对应 Turn 的资料片段，引用资料时用 [1]、[2]。"
                "只输出 JSON，不要输出 Markdown 包裹符。"
            ),
        },
        {
            "role": "user",
            "content": (
                f"当前会话标题：{title}\n"
                f"当前专题：{topic}\n\n"
                "请为下面每个 Turn 生成 assistant 回复。"
                "输出格式必须是一个 JSON 对象："
                '{"answers":[{"turnIndex":1,"assistant":"...Markdown answer..."}, ...]}' "\n\n"
                + "\n\n---\n\n".join(turn_blocks)
            ),
        },
    ]


def extract_json_object(text: str) -> dict[str, Any]:
    raw = text.strip()
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        match = re.search(r"\{[\s\S]*\}", raw)
        if match:
            return json.loads(match.group(0))
        raise


def call_openai_compatible(
    env: dict[str, str],
    messages: list[dict[str, str]],
    timeout: int,
    max_tokens: int,
) -> tuple[str, dict[str, Any]]:
    api_key = env.get("OPENAI_API_KEY", "").strip()
    base_url = env.get("OPENAI_BASE_URL", "").strip().rstrip("/")
    model = env.get("OPENAI_MODEL", "gpt-4o-mini").strip()
    mode = env.get("OPENAI_API_MODE", "chat_completions").strip().lower()
    if not api_key or not base_url:
        raise RuntimeError("OPENAI_API_KEY or OPENAI_BASE_URL is missing")

    if mode in {"responses", "response"}:
        url = f"{base_url}/responses"
        body = {
            "model": model,
            "instructions": messages[0]["content"],
            "input": [
                {
                    "role": msg["role"] if msg["role"] in {"user", "assistant"} else "user",
                    "content": [{"type": "input_text", "text": msg["content"]}],
                }
                for msg in messages[1:]
            ],
            "max_output_tokens": max_tokens,
        }
    else:
        url = f"{base_url}/chat/completions"
        body = {
            "model": model,
            "messages": messages,
            "temperature": 0.55,
            "max_tokens": max_tokens,
        }

    req = urllib.request.Request(
        url,
        data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as response:
        data = json.loads(response.read().decode("utf-8"))

    if "choices" in data:
        content = data["choices"][0]["message"]["content"]
    else:
        content = data.get("output_text") or ""
        if not content:
            parts = []
            for output in data.get("output", []):
                for part in output.get("content", []):
                    parts.append(part.get("text") or part.get("output_text") or "")
            content = "".join(parts)
    content = str(content).strip()
    if not content:
        raise RuntimeError("LLM returned empty content")
    return content, {"model": model, "mode": mode}


def evidence_for_terminal(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    result = []
    for idx, item in enumerate(items, start=1):
        locator: dict[str, Any] = {}
        try:
            locator = json.loads(item.get("chunkMetadataJson") or "{}").get("locator") or {}
        except Exception:
            locator = {}
        result.append({
            "id": str(idx),
            "kind": "workspace_source",
            "title": item.get("fileName"),
            "summary": clip(str(item.get("summary") or item.get("text") or ""), 360),
            "content": clip(str(item.get("text") or ""), 1800),
            "source": f"[{idx}] {item.get('fileName')}",
            "score": item.get("score"),
            "metadata": {
                "path": item.get("filePath"),
                "fileObjectId": item.get("fileObjectId"),
                "chunkId": item.get("chunkId"),
                "chunkIndex": item.get("chunkIndex"),
                "locator": locator,
                "retrievalPipeline": "sqlite_keyword_llm_demo_generator",
            },
        })
    return result


def content_hash(session_id: str, role: str, content: str, index: int) -> str:
    return hashlib.sha256(f"{session_id}:{role}:{content}:{index}".encode("utf-8")).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--env", default="backend/.env")
    parser.add_argument("--db", default="backend/prisma/dev.db")
    parser.add_argument("--input-md", default=DEFAULT_INPUT_MD)
    parser.add_argument("--out", default=DEFAULT_OUTPUT)
    parser.add_argument("--username", default="Zhuyexin")
    parser.add_argument("--workspace-keyword", default="数据结构")
    parser.add_argument("--start-session", type=int, default=1)
    parser.add_argument("--limit-sessions", type=int, default=1)
    parser.add_argument("--limit-turns", type=int, default=3)
    parser.add_argument("--evidence-limit", type=int, default=3)
    parser.add_argument("--call-llm", action="store_true")
    parser.add_argument("--batch-session", action="store_true")
    parser.add_argument("--batch-size", type=int, default=5)
    parser.add_argument("--timeout", type=int, default=90)
    parser.add_argument("--max-tokens", type=int, default=1600)
    parser.add_argument("--single-max-tokens", type=int, default=1800)
    parser.add_argument("--no-fallback-single", action="store_true")
    args = parser.parse_args()

    env = load_env(Path(args.env))
    sessions = parse_sessions(Path(args.input_md))
    if not sessions:
        raise RuntimeError(f"No sessions parsed from {args.input_md}")

    conn = connect_db(Path(args.db))
    workspace = find_workspace(conn, args.username, args.workspace_keyword)
    chunks = chunk_rows(conn, workspace["workspaceId"])
    if not chunks:
        raise RuntimeError(f"No KnowledgeChunk rows found for workspace {workspace['workspaceName']}")

    output_sessions = []
    total_calls = 0
    start_index = max(int(args.start_session or 1), 1) - 1
    selected_sessions = sessions[start_index:start_index + max(args.limit_sessions, 1)]
    for session in selected_sessions:
        history: list[dict[str, str]] = []
        messages = []
        session_id = f"preview-{session['index']:02d}-{int(time.time())}"
        created_base = dt.datetime(2026, 7, 1, 20, 0, tzinfo=dt.timezone(dt.timedelta(hours=8)))
        planned_turns = []
        for turn in session["turns"][: max(args.limit_turns, 1)]:
            evidence = select_evidence(chunks, session["topic"], turn["user"], args.evidence_limit)
            planned_turns.append({**turn, "evidence": evidence})

        batch_answers: dict[int, str] = {}
        batch_meta: dict[str, Any] = {"called": False}
        if args.call_llm and args.batch_session:
            batch_errors: list[str] = []
            batch_size = max(1, int(args.batch_size or 1))
            for start in range(0, len(planned_turns), batch_size):
                batch_turns = planned_turns[start:start + batch_size]
                try:
                    batch_prompt = build_batch_prompt(session["topic"], session["title"], batch_turns)
                    raw_reply, one_meta = call_openai_compatible(env, batch_prompt, args.timeout, args.max_tokens)
                    parsed = extract_json_object(raw_reply)
                    answer_items = parsed.get("answers", [])
                    valid_indices = {int(turn["index"]) for turn in batch_turns}
                    relative_indices = set(range(1, len(batch_turns) + 1))
                    returned_indices = {
                        int(item.get("turnIndex"))
                        for item in answer_items
                        if str(item.get("turnIndex", "")).isdigit()
                    }
                    use_relative_order = not returned_indices.intersection(valid_indices) and returned_indices.issubset(relative_indices)
                    for offset, item in enumerate(answer_items):
                        raw_index = int(item.get("turnIndex") or 0)
                        turn_index = int(batch_turns[offset]["index"]) if use_relative_order and offset < len(batch_turns) else raw_index
                        if turn_index:
                            batch_answers[turn_index] = str(item.get("assistant") or "").strip()
                    total_calls += 1
                    batch_meta = {
                        **one_meta,
                        "called": True,
                        "batchSession": True,
                        "batchSize": batch_size,
                        "answerCount": len(batch_answers),
                    }
                except Exception as exc:
                    batch_errors.append(f"turns {batch_turns[0]['index']}-{batch_turns[-1]['index']}: {str(exc)[:240]}")
            if batch_errors:
                batch_meta = {
                    **batch_meta,
                    "called": True,
                    "batchSession": True,
                    "batchSize": batch_size,
                    "answerCount": len(batch_answers),
                    "errors": batch_errors,
                }
            if not args.no_fallback_single:
                fallback_history: list[dict[str, str]] = []
                for turn in planned_turns:
                    turn_index = int(turn["index"])
                    if batch_answers.get(turn_index):
                        fallback_history.append({"role": "user", "content": turn["user"]})
                        fallback_history.append({"role": "assistant", "content": batch_answers[turn_index]})
                        continue
                    try:
                        fallback_prompt = build_prompt(session["topic"], fallback_history, turn["user"], turn["evidence"])
                        raw_answer, one_meta = call_openai_compatible(
                            env,
                            fallback_prompt,
                            args.timeout,
                            args.single_max_tokens,
                        )
                        batch_answers[turn_index] = raw_answer
                        total_calls += 1
                        batch_meta = {
                            **one_meta,
                            "called": True,
                            "batchSession": True,
                            "batchSize": batch_size,
                            "fallbackSingle": True,
                            "answerCount": len(batch_answers),
                            "errors": batch_errors,
                        }
                        fallback_history.append({"role": "user", "content": turn["user"]})
                        fallback_history.append({"role": "assistant", "content": raw_answer})
                    except Exception as exc:
                        batch_errors.append(f"fallback turn {turn_index}: {str(exc)[:240]}")

        for turn in planned_turns:
            question = turn["user"]
            evidence = turn["evidence"]
            prompt_messages = build_prompt(session["topic"], history, question, evidence)
            assistant = ""
            llm_meta: dict[str, Any] = {"called": False}
            if args.call_llm and args.batch_session:
                assistant = batch_answers.get(int(turn["index"]), "")
                llm_meta = dict(batch_meta)
            elif args.call_llm:
                try:
                    assistant, llm_meta = call_openai_compatible(env, prompt_messages, args.timeout, args.max_tokens)
                    llm_meta["called"] = True
                    total_calls += 1
                except (urllib.error.URLError, urllib.error.HTTPError, RuntimeError, TimeoutError) as exc:
                    assistant = ""
                    llm_meta = {"called": True, "error": str(exc)[:500]}

            user_created = created_base + dt.timedelta(minutes=(turn["index"] - 1) * 7)
            assistant_created = user_created + dt.timedelta(minutes=2)
            terminal_evidence = evidence_for_terminal(evidence)
            messages.append({
                "role": "user",
                "content": question,
                "createdAt": user_created.isoformat(),
                "metadataJson": {
                    "terminalMessage": {"role": "user", "content": question},
                    "semanticReady": False,
                    "embeddingQueued": True,
                    "embeddingVersion": "conversation-search-v2",
                },
                "contentHash": content_hash(session_id, "user", question, len(messages)),
            })
            messages.append({
                "role": "assistant",
                "content": assistant,
                "createdAt": assistant_created.isoformat(),
                "metadataJson": {
                    "terminalMessage": {
                        "role": "assistant",
                        "content": assistant,
                        "mode": "chat",
                        "evidence": terminal_evidence,
                        "followUps": [],
                        "askUserToSave": None,
                    },
                    "semanticReady": False,
                    "embeddingQueued": True,
                    "embeddingVersion": "conversation-search-v2",
                    "llmMeta": llm_meta,
                    "promptPreview": prompt_messages[-1]["content"][:2400],
                },
                "contentHash": content_hash(session_id, "assistant", assistant, len(messages)),
            })
            history.append({"role": "user", "content": question})
            if assistant:
                history.append({"role": "assistant", "content": assistant})

        selected_sources = {}
        for message in messages:
            tm = message["metadataJson"].get("terminalMessage", {})
            for item in tm.get("evidence", []) or []:
                meta = item.get("metadata", {})
                file_id = meta.get("fileObjectId")
                if file_id:
                    selected_sources[file_id] = {
                        "fileId": file_id,
                        "mode": "focused",
                        "name": item.get("title"),
                        "path": meta.get("path"),
                    }
        output_sessions.append({
            "session": {
                "id": session_id,
                "title": session["title"],
                "source": "terminal_chat",
                "workspaceId": workspace["workspaceId"],
                "workbenchId": None,
                "userId": workspace["userId"],
                "metadataJson": {
                    "mode": "chat",
                    "seedTag": "demo_dsalgo_llm_direct_v1",
                    "terminalPersisted": True,
                    "selectedSources": list(selected_sources.values()),
                    "chatFiles": [],
                    "status": "completed",
                    "generator": "scripts/generate-dsalgo-demo-chat-llm.py",
                },
            },
            "messages": messages,
        })

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps({
        "generatedAt": dt.datetime.now(dt.timezone.utc).isoformat(),
        "workspace": workspace,
        "callLlm": bool(args.call_llm),
        "totalLlmCalls": total_calls,
        "sessions": output_sessions,
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {out_path}")
    print(f"workspace={workspace['workspaceName']} user={workspace['username']} chunks={len(chunks)} sessions={len(output_sessions)} llmCalls={total_calls}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
