"""Per-visitor Playground / Free Trial quota tracker (1 PDF upload, 3 questions)."""

import sqlite3
from pathlib import Path
from fastapi import HTTPException, Request

from config import BASE_DIR, settings

QUOTA_DB = BASE_DIR / "data" / "playground_quota.db"


def _get_conn() -> sqlite3.Connection:
    QUOTA_DB.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(QUOTA_DB)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS visitor_quota (
            visitor_key TEXT PRIMARY KEY,
            uploads_used INTEGER NOT NULL DEFAULT 0,
            questions_used INTEGER NOT NULL DEFAULT 0
        )
        """
    )
    return conn


def resolve_visitor_id(request: Request) -> str:
    """Resolve visitor identifier from X-Visitor-Id header or client IP."""
    vid = (request.headers.get("X-Visitor-Id") or "").strip()
    if vid:
        return vid[:64]
    client_host = request.client.host if request.client else "anonymous"
    return f"ip_{client_host}"


def get_quota_status(visitor_id: str) -> dict:
    """Return current playground usage and remaining allowance for a visitor."""
    if not settings.PLAYGROUND_MODE:
        return {
            "playground_mode": False,
            "uploads_used": 0,
            "max_uploads": None,
            "uploads_remaining": None,
            "questions_used": 0,
            "max_questions": None,
            "questions_remaining": None,
        }

    with _get_conn() as conn:
        row = conn.execute(
            "SELECT uploads_used, questions_used FROM visitor_quota WHERE visitor_key = ?",
            (visitor_id,),
        ).fetchone()
    uploads_used = int(row[0]) if row else 0
    questions_used = int(row[1]) if row else 0

    return {
        "playground_mode": True,
        "uploads_used": uploads_used,
        "max_uploads": settings.PLAYGROUND_MAX_UPLOADS,
        "uploads_remaining": max(0, settings.PLAYGROUND_MAX_UPLOADS - uploads_used),
        "questions_used": questions_used,
        "max_questions": settings.PLAYGROUND_MAX_QUESTIONS,
        "questions_remaining": max(0, settings.PLAYGROUND_MAX_QUESTIONS - questions_used),
    }


def check_and_increment_upload(visitor_id: str) -> None:
    """Enforce max PDF uploads per visitor in Playground Mode."""
    if not settings.PLAYGROUND_MODE:
        return
    status = get_quota_status(visitor_id)
    if status["uploads_remaining"] <= 0:
        raise HTTPException(
            status_code=429,
            detail=(
                f"Free trial limit reached: you can upload up to {settings.PLAYGROUND_MAX_UPLOADS} PDF. "
                "Clone QueryMind from /landing to self-host with unlimited uploads."
            ),
        )
    with _get_conn() as conn:
        conn.execute(
            """
            INSERT INTO visitor_quota (visitor_key, uploads_used, questions_used)
            VALUES (?, 1, 0)
            ON CONFLICT(visitor_key) DO UPDATE SET uploads_used = uploads_used + 1
            """,
            (visitor_id,),
        )
        conn.commit()


def check_and_increment_question(visitor_id: str) -> None:
    """Enforce max questions per visitor in Playground Mode."""
    if not settings.PLAYGROUND_MODE:
        return
    status = get_quota_status(visitor_id)
    if status["questions_remaining"] <= 0:
        raise HTTPException(
            status_code=429,
            detail=(
                f"Free trial limit reached: you have used all {settings.PLAYGROUND_MAX_QUESTIONS} trial questions. "
                "Clone QueryMind from /landing to self-host for unlimited usage."
            ),
        )
    with _get_conn() as conn:
        conn.execute(
            """
            INSERT INTO visitor_quota (visitor_key, uploads_used, questions_used)
            VALUES (?, 0, 1)
            ON CONFLICT(visitor_key) DO UPDATE SET questions_used = questions_used + 1
            """,
            (visitor_id,),
        )
        conn.commit()
