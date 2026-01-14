"""SQLite-based conversation memory."""

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any


class SQLiteMemory:
    """SQLite storage for conversation history."""

    def __init__(self, db_path: str | Path = "fagent.db") -> None:
        self.db_path = Path(db_path)
        self._init_db()

    def _init_db(self) -> None:
        """Initialize the database schema."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS conversations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT,
                    tool_calls TEXT,
                    tool_call_id TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_session_id
                ON conversations(session_id)
            """)
            conn.commit()

    def save_message(
        self,
        session_id: str,
        message: dict[str, Any],
    ) -> None:
        """Save a message to the database."""
        with sqlite3.connect(self.db_path) as conn:
            tool_calls = message.get("tool_calls")
            if tool_calls:
                tool_calls = json.dumps(tool_calls)

            conn.execute(
                """
                INSERT INTO conversations
                (session_id, role, content, tool_calls, tool_call_id, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    session_id,
                    message["role"],
                    message.get("content"),
                    tool_calls,
                    message.get("tool_call_id"),
                    datetime.now().isoformat(),
                ),
            )
            conn.commit()

    def load_session(self, session_id: str) -> list[dict[str, Any]]:
        """Load all messages for a session."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                """
                SELECT role, content, tool_calls, tool_call_id
                FROM conversations
                WHERE session_id = ?
                ORDER BY id
                """,
                (session_id,),
            )
            messages = []
            for row in cursor:
                msg: dict[str, Any] = {
                    "role": row["role"],
                    "content": row["content"],
                }
                if row["tool_calls"]:
                    msg["tool_calls"] = json.loads(row["tool_calls"])
                if row["tool_call_id"]:
                    msg["tool_call_id"] = row["tool_call_id"]
                messages.append(msg)
            return messages

    def list_sessions(self) -> list[dict[str, Any]]:
        """List all sessions with their last message time."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("""
                SELECT session_id, MAX(created_at) as last_message
                FROM conversations
                GROUP BY session_id
                ORDER BY last_message DESC
            """)
            return [
                {"session_id": row["session_id"], "last_message": row["last_message"]}
                for row in cursor
            ]

    def delete_session(self, session_id: str) -> None:
        """Delete all messages for a session."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "DELETE FROM conversations WHERE session_id = ?",
                (session_id,),
            )
            conn.commit()

    def clear_all(self) -> None:
        """Delete all conversations."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("DELETE FROM conversations")
            conn.commit()
