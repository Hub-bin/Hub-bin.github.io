"""SQLite 기반 수집/가공/예약발행 상태 관리 모듈."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG_PATH = REPO_ROOT / "pipeline" / "config.yaml"


def load_config(config_path: Path | None = None) -> dict[str, Any]:
    path = config_path or DEFAULT_CONFIG_PATH
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def resolve_repo_path(rel_or_abs: str | Path) -> Path:
    p = Path(rel_or_abs)
    return p if p.is_absolute() else REPO_ROOT / p


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def get_connection(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path) -> None:
    with get_connection(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                gallery_id TEXT NOT NULL,
                gallery_name TEXT NOT NULL,
                post_no TEXT NOT NULL,
                url TEXT NOT NULL,
                title TEXT NOT NULL,
                author TEXT DEFAULT '',
                created_raw TEXT DEFAULT '',
                views INTEGER DEFAULT 0,
                recommends INTEGER DEFAULT 0,
                comments_count INTEGER DEFAULT 0,
                body_text TEXT DEFAULT '',
                image_count INTEGER DEFAULT 0,
                status TEXT NOT NULL DEFAULT 'collected',
                reject_reason TEXT DEFAULT '',
                published_slug TEXT DEFAULT '',
                scheduled_pub_date TEXT DEFAULT '',
                collected_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                UNIQUE(gallery_id, post_no)
            )
            """
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_articles_status ON articles(status)"
        )
        conn.commit()


def article_exists(conn: sqlite3.Connection, gallery_id: str, post_no: str) -> bool:
    row = conn.execute(
        "SELECT 1 FROM articles WHERE gallery_id = ? AND post_no = ?",
        (gallery_id, str(post_no)),
    ).fetchone()
    return row is not None


def insert_article(conn: sqlite3.Connection, data: dict[str, Any]) -> int | None:
    now = utc_now_iso()
    cur = conn.execute(
        """
        INSERT OR IGNORE INTO articles (
            gallery_id, gallery_name, post_no, url, title, author, created_raw,
            views, recommends, comments_count, body_text, image_count,
            status, reject_reason, collected_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            data["gallery_id"],
            data["gallery_name"],
            str(data["post_no"]),
            data["url"],
            data["title"],
            data.get("author", ""),
            data.get("created_raw", ""),
            int(data.get("views", 0)),
            int(data.get("recommends", 0)),
            int(data.get("comments_count", 0)),
            data.get("body_text", ""),
            int(data.get("image_count", 0)),
            data.get("status", "collected"),
            data.get("reject_reason", ""),
            now,
            now,
        ),
    )
    conn.commit()
    return cur.lastrowid if cur.rowcount > 0 else None


def fetch_by_status(
    conn: sqlite3.Connection, statuses: list[str], limit: int = 20
) -> list[dict[str, Any]]:
    placeholders = ",".join("?" for _ in statuses)
    rows = conn.execute(
        f"""
        SELECT * FROM articles
        WHERE status IN ({placeholders})
        ORDER BY recommends DESC, views DESC, id DESC
        LIMIT ?
        """,
        (*statuses, limit),
    ).fetchall()
    return [dict(r) for r in rows]


def update_article_status(
    conn: sqlite3.Connection,
    article_id: int,
    status: str,
    *,
    reject_reason: str = "",
    published_slug: str = "",
    scheduled_pub_date: str = "",
) -> None:
    conn.execute(
        """
        UPDATE articles
        SET status = ?,
            reject_reason = COALESCE(NULLIF(?, ''), reject_reason),
            published_slug = COALESCE(NULLIF(?, ''), published_slug),
            scheduled_pub_date = COALESCE(NULLIF(?, ''), scheduled_pub_date),
            updated_at = ?
        WHERE id = ?
        """,
        (
            status,
            reject_reason,
            published_slug,
            scheduled_pub_date,
            utc_now_iso(),
            article_id,
        ),
    )
    conn.commit()


def get_status_summary(conn: sqlite3.Connection) -> dict[str, int]:
    rows = conn.execute(
        "SELECT status, COUNT(*) AS cnt FROM articles GROUP BY status"
    ).fetchall()
    return {row["status"]: int(row["cnt"]) for row in rows}
