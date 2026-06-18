"""Хранение резюме по user_id в SQLite (поля в JSON)."""
from __future__ import annotations

import json

import aiosqlite


class Database:
    def __init__(self, path: str) -> None:
        self.path = path

    async def init(self) -> None:
        async with aiosqlite.connect(self.path) as db:
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS resumes (
                    user_id INTEGER PRIMARY KEY,
                    data TEXT NOT NULL DEFAULT '{}',
                    updated_at TEXT DEFAULT (datetime('now'))
                )
                """
            )
            await db.commit()

    async def get(self, user_id: int) -> dict:
        async with aiosqlite.connect(self.path) as db:
            cur = await db.execute("SELECT data FROM resumes WHERE user_id=?", (user_id,))
            row = await cur.fetchone()
            return json.loads(row[0]) if row else {}

    async def save(self, user_id: int, data: dict) -> None:
        async with aiosqlite.connect(self.path) as db:
            await db.execute(
                "INSERT INTO resumes(user_id, data, updated_at) VALUES(?,?,datetime('now')) "
                "ON CONFLICT(user_id) DO UPDATE SET data=excluded.data, updated_at=datetime('now')",
                (user_id, json.dumps(data, ensure_ascii=False)),
            )
            await db.commit()
