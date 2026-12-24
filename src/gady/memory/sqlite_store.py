"""Almacenamiento conversacional persistente con SQLite."""

from __future__ import annotations

import sqlite3
from pathlib import Path


class SQLiteMemoryStore:
    def __init__(self, database_path: str = "data/gady.sqlite3") -> None:
        self.database_path = database_path
        self._memory_connection = None
        if database_path == ":memory:":
            self._memory_connection = sqlite3.connect(":memory:")
        else:
            Path(database_path).parent.mkdir(parents=True, exist_ok=True)

        with self._connect() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id TEXT NOT NULL,
                    role TEXT NOT NULL CHECK(role IN ('user', 'assistant', 'system')),
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
            """)
            connection.execute("""
                CREATE INDEX IF NOT EXISTS idx_messages_conversation
                ON messages(conversation_id, id)
            """)

    def _connect(self) -> sqlite3.Connection:
        if self._memory_connection is not None:
            return self._memory_connection
        return sqlite3.connect(self.database_path)

    def add_message(self, conversation_id: str, role: str, content: str) -> None:
        if role not in {"user", "assistant", "system"}:
            raise ValueError("Rol de mensaje no válido")
        if not conversation_id or not content:
            raise ValueError("conversation_id y content no pueden estar vacíos")
        with self._connect() as connection:
            connection.execute(
                "INSERT INTO messages (conversation_id, role, content) VALUES (?, ?, ?)",
                (conversation_id, role, content),
            )

    def get_recent_messages(
        self, conversation_id: str, limit: int = 20
    ) -> list[dict[str, str]]:
        if limit < 1:
            raise ValueError("limit debe ser mayor que cero")
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT role, content FROM (
                    SELECT id, role, content
                    FROM messages
                    WHERE conversation_id = ?
                    ORDER BY id DESC
                    LIMIT ?
                )
                ORDER BY id ASC
                """,
                (conversation_id, limit),
            ).fetchall()
        return [{"role": role, "content": content} for role, content in rows]
