"""SQLite persistence for audit records and generated reports."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

SCHEMA = """
CREATE TABLE IF NOT EXISTS audit_reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    plate TEXT NOT NULL,
    status TEXT NOT NULL,
    score INTEGER NOT NULL,
    payload TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_audit_reports_plate ON audit_reports(plate);
CREATE INDEX IF NOT EXISTS idx_audit_reports_created_at ON audit_reports(created_at);
"""


def connect(db_path: str | Path) -> sqlite3.Connection:
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.executescript(SCHEMA)
    return connection


def save_report(db_path: str | Path, result: dict[str, Any]) -> int:
    record = result["record"]
    with connect(db_path) as connection:
        cursor = connection.execute(
            "INSERT INTO audit_reports (plate, status, score, payload) VALUES (?, ?, ?, ?)",
            (record["plate"], result["status"], result["score"], json.dumps(result, ensure_ascii=False)),
        )
        return int(cursor.lastrowid)


def list_reports(db_path: str | Path, limit: int = 100) -> list[dict[str, Any]]:
    with connect(db_path) as connection:
        rows = connection.execute(
            "SELECT id, plate, status, score, payload, created_at FROM audit_reports ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    reports: list[dict[str, Any]] = []
    for row in rows:
        payload = json.loads(row["payload"])
        payload.update({"id": row["id"], "created_at": row["created_at"]})
        reports.append(payload)
    return reports
