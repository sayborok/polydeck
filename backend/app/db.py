from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from typing import Any

from .config import DB_PATH, ensure_workspace


def _connect() -> sqlite3.Connection:
    ensure_workspace()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with _connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS projects (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                prompt TEXT NOT NULL DEFAULT '',
                style TEXT NOT NULL DEFAULT 'stylized',
                detail TEXT NOT NULL DEFAULT 'standard',
                code TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL DEFAULT 'ok',
                stats_json TEXT NOT NULL DEFAULT '{}',
                duration_ms INTEGER NOT NULL DEFAULT 0,
                logs TEXT NOT NULL DEFAULT '',
                error TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def upsert_project(
    *,
    project_id: str,
    title: str,
    prompt: str,
    style: str,
    detail: str,
    code: str,
    status: str,
    stats: dict[str, Any],
    duration_ms: int,
    logs: str,
    error: str | None,
) -> dict[str, Any]:
    now = _now_iso()
    stats_json = json.dumps(stats)
    with _connect() as conn:
        existing = conn.execute(
            "SELECT created_at FROM projects WHERE id = ?", (project_id,)
        ).fetchone()
        created_at = existing["created_at"] if existing else now
        conn.execute(
            """
            INSERT INTO projects (
                id, title, prompt, style, detail, code, status,
                stats_json, duration_ms, logs, error, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                title = excluded.title,
                prompt = excluded.prompt,
                style = excluded.style,
                detail = excluded.detail,
                code = excluded.code,
                status = excluded.status,
                stats_json = excluded.stats_json,
                duration_ms = excluded.duration_ms,
                logs = excluded.logs,
                error = excluded.error,
                updated_at = excluded.updated_at
            """,
            (
                project_id,
                title,
                prompt,
                style,
                detail,
                code,
                status,
                stats_json,
                duration_ms,
                logs,
                error,
                created_at,
                now,
            ),
        )
        conn.commit()
    return get_project(project_id) or {}


def _row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    item = dict(row)
    try:
        item["stats"] = json.loads(item.pop("stats_json", "{}") or "{}")
    except json.JSONDecodeError:
        item["stats"] = {}
    return item


def list_projects(limit: int = 50) -> list[dict[str, Any]]:
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM projects ORDER BY updated_at DESC LIMIT ?", (limit,)
        ).fetchall()
    return [_row_to_dict(r) for r in rows]


def get_project(project_id: str) -> dict[str, Any] | None:
    with _connect() as conn:
        row = conn.execute(
            "SELECT * FROM projects WHERE id = ?", (project_id,)
        ).fetchone()
    return _row_to_dict(row) if row else None


def delete_project(project_id: str) -> bool:
    with _connect() as conn:
        cur = conn.execute("DELETE FROM projects WHERE id = ?", (project_id,))
        conn.commit()
        return cur.rowcount > 0
