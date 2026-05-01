from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Iterable

from neuroforge_agent.schemas import AgentResult, utc_now


class MemoryStore:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.path)

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS runs (
                    run_id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL,
                    prompt TEXT NOT NULL,
                    final_answer TEXT NOT NULL,
                    score REAL NOT NULL,
                    passed INTEGER NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS facts (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )

    def remember_result(self, result: AgentResult) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO runs
                (run_id, created_at, prompt, final_answer, score, passed)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    result.run_id,
                    result.created_at,
                    result.prompt,
                    result.final_answer,
                    result.evaluation.score,
                    int(result.evaluation.passed),
                ),
            )

    def remember_fact(self, key: str, value: str) -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO facts (key, value, updated_at) VALUES (?, ?, ?)",
                (key.lower().strip(), value.strip(), utc_now()),
            )

    def recent_runs(self, limit: int = 5) -> list[dict[str, str | float | bool]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT run_id, created_at, prompt, final_answer, score, passed
                FROM runs ORDER BY created_at DESC LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [
            {
                "run_id": row[0],
                "created_at": row[1],
                "prompt": row[2],
                "final_answer": row[3],
                "score": row[4],
                "passed": bool(row[5]),
            }
            for row in rows
        ]

    def export_jsonl(self, rows: Iterable[dict[str, object]]) -> str:
        return "\n".join(json.dumps(row, ensure_ascii=False) for row in rows)
