#!/usr/bin/env python3
from __future__ import annotations

import json
import sqlite3


SEED_TAG = "demo_dsalgo_llm_direct_v1"
DB_PATH = "backend/prisma/dev.db"


def main() -> int:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    sessions = conn.execute(
        "select id,title,source,metadataJson,createdAt,updatedAt from ConversationSession where metadataJson like ? order by createdAt",
        (f"%{SEED_TAG}%",),
    ).fetchall()
    print("sessions", len(sessions))
    message_total = 0
    bad: list[tuple] = []
    for idx, session in enumerate(sessions, 1):
        messages = conn.execute(
            "select role,content,metadataJson,createdAt from ConversationMessage where sessionId=? order by createdAt,id",
            (session["id"],),
        ).fetchall()
        message_total += len(messages)
        roles = [message["role"] for message in messages]
        assistants = [message for message in messages if message["role"] == "assistant"]
        ev_missing = 0
        fu_missing = 0
        content_mismatch = 0
        for message in assistants:
            metadata = json.loads(message["metadataJson"] or "{}")
            terminal = metadata.get("terminalMessage") or {}
            if terminal.get("content") != message["content"]:
                content_mismatch += 1
            if not terminal.get("evidence"):
                ev_missing += 1
            if not terminal.get("followUps"):
                fu_missing += 1
        if len(messages) == 0 or roles[0] != "user" or any(roles[i] == roles[i - 1] for i in range(1, len(roles))):
            bad.append((idx, session["title"], "role_order", roles))
        if ev_missing or fu_missing or content_mismatch:
            bad.append((idx, session["title"], "metadata", ev_missing, fu_missing, content_mismatch))
        print(
            f"{idx:02d} {session['title']} messages={len(messages)} assistants={len(assistants)} "
            f"ev_missing={ev_missing} fu_missing={fu_missing} content_mismatch={content_mismatch}"
        )
    print("message_total", message_total)
    print("bad", bad)
    conn.close()
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
