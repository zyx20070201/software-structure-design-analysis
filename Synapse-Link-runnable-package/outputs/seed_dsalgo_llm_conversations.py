#!/usr/bin/env python3
"""
Seed polished data-structure LLM demo conversations into the production SQLite DB.

This script is intentionally conservative:
- validates workspace/user/evidence references before writing
- creates a SQLite backup using the backup API
- removes existing rows with the same seedTag when --replace-existing is used
- requires --write to mutate the database
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import shutil
import sqlite3
import sys
import uuid
from pathlib import Path
from typing import Any


DEFAULT_INPUT = "outputs/dsalgo_llm_preview.server.all10_mixed.polished.json"
DEFAULT_DB = "backend/prisma/dev.db"


def utc_now_compact() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d-%H%M%S")


def json_dumps(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def content_hash(session_id: str, role: str, content: str, index: int) -> str:
    return hashlib.sha256(f"{session_id}:{role}:{content}:{index}".encode("utf-8")).hexdigest()


def connect(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def backup_database(conn: sqlite3.Connection, db_path: Path, backup_dir: Path) -> Path:
    backup_dir.mkdir(parents=True, exist_ok=True)
    backup_path = backup_dir / f"{db_path.name}.before-dsalgo-llm-chat-{utc_now_compact()}"
    dest = sqlite3.connect(str(backup_path))
    try:
        conn.backup(dest)
    finally:
        dest.close()

    # These sidecars are not needed for the SQLite backup copy, but keeping them
    # nearby helps diagnose live WAL state if a rollback is ever needed.
    for suffix in ("-wal", "-shm"):
        sidecar = Path(f"{db_path}{suffix}")
        if sidecar.exists():
            shutil.copy2(sidecar, Path(f"{backup_path}{suffix}"))
    return backup_path


def extract_seed_tag(data: dict[str, Any], explicit: str | None) -> str:
    if explicit:
        return explicit
    for item in data.get("sessions", []):
        tag = item.get("session", {}).get("metadataJson", {}).get("seedTag")
        if tag:
            return str(tag)
    return "demo_dsalgo_llm_direct_v1"


def validate_payload(data: dict[str, Any]) -> tuple[int, int]:
    sessions = data.get("sessions")
    if not isinstance(sessions, list) or not sessions:
        raise ValueError("Input JSON must contain a non-empty sessions array")
    message_count = 0
    for idx, item in enumerate(sessions, start=1):
        session = item.get("session")
        messages = item.get("messages")
        if not isinstance(session, dict):
            raise ValueError(f"Session {idx} missing session object")
        if not isinstance(messages, list) or not messages:
            raise ValueError(f"Session {idx} missing messages")
        if not session.get("workspaceId") or not session.get("userId"):
            raise ValueError(f"Session {idx} missing workspaceId/userId")
        for midx, message in enumerate(messages):
            if message.get("role") not in {"user", "assistant"}:
                raise ValueError(f"Session {idx} message {midx} has invalid role")
            if not isinstance(message.get("content"), str):
                raise ValueError(f"Session {idx} message {midx} content must be string")
        message_count += len(messages)
    return len(sessions), message_count


def validate_db_references(conn: sqlite3.Connection, data: dict[str, Any]) -> None:
    workspace_ids = {item["session"]["workspaceId"] for item in data["sessions"]}
    user_ids = {item["session"]["userId"] for item in data["sessions"]}
    if len(workspace_ids) != 1 or len(user_ids) != 1:
        raise ValueError(f"Expected exactly one workspace/user, got workspaces={workspace_ids}, users={user_ids}")
    workspace_id = next(iter(workspace_ids))
    user_id = next(iter(user_ids))

    workspace = conn.execute(
        "select id, name, userId from Workspace where id = ?",
        (workspace_id,),
    ).fetchone()
    if not workspace:
        raise ValueError(f"Workspace not found: {workspace_id}")
    user = conn.execute("select id, username from User where id = ?", (user_id,)).fetchone()
    if not user:
        raise ValueError(f"User not found: {user_id}")
    if workspace["userId"] != user_id:
        raise ValueError(f"Workspace userId mismatch: workspace.userId={workspace['userId']} payload.userId={user_id}")

    missing_files: set[str] = set()
    missing_chunks: set[str] = set()
    evidence_count = 0
    for item in data["sessions"]:
        for message in item["messages"]:
            terminal = message.get("metadataJson", {}).get("terminalMessage", {})
            for evidence in terminal.get("evidence", []) or []:
                evidence_count += 1
                meta = evidence.get("metadata", {}) or {}
                file_id = meta.get("fileObjectId")
                chunk_id = meta.get("chunkId")
                if file_id and not conn.execute(
                    "select 1 from FileSystemObject where id = ? and workspaceId = ?",
                    (file_id, workspace_id),
                ).fetchone():
                    missing_files.add(str(file_id))
                if chunk_id and not conn.execute(
                    "select 1 from KnowledgeChunk where id = ? and workspaceId = ?",
                    (chunk_id, workspace_id),
                ).fetchone():
                    missing_chunks.add(str(chunk_id))
    if missing_files or missing_chunks:
        raise ValueError(
            f"Missing evidence references: files={sorted(missing_files)[:5]}, chunks={sorted(missing_chunks)[:5]}"
        )
    print(f"Validated workspace={workspace['name']} user={user['username']} evidenceItems={evidence_count}")


def existing_seed_sessions(conn: sqlite3.Connection, seed_tag: str) -> list[str]:
    return [
        row["id"]
        for row in conn.execute(
            "select id from ConversationSession where metadataJson like ?",
            (f"%{seed_tag}%",),
        ).fetchall()
    ]


def insert_payload(conn: sqlite3.Connection, data: dict[str, Any], seed_tag: str, replace_existing: bool) -> tuple[int, int, int]:
    existing_ids = existing_seed_sessions(conn, seed_tag)
    deleted = 0
    if existing_ids:
        if not replace_existing:
            raise RuntimeError(f"Found {len(existing_ids)} existing sessions with seedTag={seed_tag}; use --replace-existing")
        placeholders = ",".join("?" for _ in existing_ids)
        deleted += conn.execute(
            f"delete from ConversationMessage where sessionId in ({placeholders})",
            existing_ids,
        ).rowcount
        conn.execute(
            f"delete from ConversationSession where id in ({placeholders})",
            existing_ids,
        )

    inserted_sessions = 0
    inserted_messages = 0
    for session_index, item in enumerate(data["sessions"], start=1):
        source_session = item["session"]
        messages = item["messages"]
        new_session_id = str(uuid.uuid4())
        first_created = messages[0].get("createdAt") or dt.datetime.now(dt.timezone.utc).isoformat()
        last_created = messages[-1].get("createdAt") or first_created
        session_metadata = dict(source_session.get("metadataJson") or {})
        session_metadata.update({
            "seedTag": seed_tag,
            "seededFrom": "outputs/dsalgo_llm_preview.server.all10_mixed.polished.json",
            "sourcePreviewSessionId": source_session.get("id"),
            "seededAt": dt.datetime.now(dt.timezone.utc).isoformat(),
            "turnCount": sum(1 for message in messages if message.get("role") == "assistant"),
        })
        conn.execute(
            """
            insert into ConversationSession
              (id, workspaceId, workbenchId, userId, title, source, metadataJson, createdAt, updatedAt)
            values (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                new_session_id,
                source_session["workspaceId"],
                source_session.get("workbenchId"),
                source_session["userId"],
                source_session.get("title") or "",
                source_session.get("source") or "terminal_chat",
                json_dumps(session_metadata),
                first_created,
                last_created,
            ),
        )
        inserted_sessions += 1

        for message_index, source_message in enumerate(messages):
            content = source_message.get("content") or ""
            role = source_message["role"]
            metadata = dict(source_message.get("metadataJson") or {})
            terminal = metadata.get("terminalMessage")
            if isinstance(terminal, dict):
                terminal = dict(terminal)
                terminal["content"] = content
                metadata["terminalMessage"] = terminal
            metadata.update({
                "seedTag": seed_tag,
                "sourcePreviewSessionId": source_session.get("id"),
                "sourcePreviewMessageIndex": message_index,
            })
            conn.execute(
                """
                insert into ConversationMessage
                  (id, sessionId, workspaceId, workbenchId, userId, role, content, contentHash, metadataJson, createdAt)
                values (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    str(uuid.uuid4()),
                    new_session_id,
                    source_session["workspaceId"],
                    source_session.get("workbenchId"),
                    source_session["userId"],
                    role,
                    content,
                    content_hash(new_session_id, role, content, message_index),
                    json_dumps(metadata),
                    source_message.get("createdAt") or first_created,
                ),
            )
            inserted_messages += 1
        print(f"Inserted session {session_index:02d}: {source_session.get('title')} ({len(messages)} messages)")

    return inserted_sessions, inserted_messages, deleted


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=DEFAULT_INPUT)
    parser.add_argument("--db", default=DEFAULT_DB)
    parser.add_argument("--backup-dir", default="backups")
    parser.add_argument("--seed-tag", default="")
    parser.add_argument("--replace-existing", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()

    input_path = Path(args.input)
    db_path = Path(args.db)
    data = json.loads(input_path.read_text(encoding="utf-8"))
    seed_tag = extract_seed_tag(data, args.seed_tag or None)
    session_count, message_count = validate_payload(data)
    print(f"Payload sessions={session_count} messages={message_count} seedTag={seed_tag}")

    conn = connect(db_path)
    try:
        validate_db_references(conn, data)
        existing_count = len(existing_seed_sessions(conn, seed_tag))
        print(f"Existing sessions with seedTag={seed_tag}: {existing_count}")
        if not args.write:
            print("Dry run only. Re-run with --write to mutate the database.")
            return 0

        backup_path = backup_database(conn, db_path, Path(args.backup_dir))
        print(f"Backup created: {backup_path}")
        with conn:
            inserted_sessions, inserted_messages, deleted_messages = insert_payload(
                conn,
                data,
                seed_tag,
                replace_existing=args.replace_existing,
            )
        print(
            f"Done. Inserted sessions={inserted_sessions} messages={inserted_messages} "
            f"deletedMessages={deleted_messages} backup={backup_path}"
        )
        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
