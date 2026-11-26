"""MongoDB Atlas client for chat sessions, message history, and PDF upload logs."""

import uuid
from datetime import datetime, timezone
from functools import lru_cache
from typing import Any

from pymongo import ASCENDING, MongoClient
from pymongo.database import Database

from config import settings


@lru_cache(maxsize=1)
def get_mongo_client() -> MongoClient:
    """Create and cache a MongoClient connected to MongoDB Atlas."""
    return MongoClient(settings.MONGODB_URI, serverSelectionTimeoutMS=15000)


def get_db() -> Database:
    """Return the configured MongoDB database and ensure indexes exist."""
    db = get_mongo_client()[settings.MONGODB_DB]
    return db


def ensure_indexes() -> None:
    """Create collections and indexes if they do not exist yet."""
    db = get_db()
    db["sessions"].create_index([("session_id", ASCENDING)], unique=True)
    db["messages"].create_index([("session_id", ASCENDING), ("created_at", ASCENDING)])
    db["upload_logs"].create_index([("created_at", ASCENDING)])


def create_session(sector: str = "all", session_id: str | None = None) -> str:
    """Create a new chat session in MongoDB and return its session_id."""
    db = get_db()
    sid = session_id or str(uuid.uuid4())
    now = datetime.now(timezone.utc)
    db["sessions"].update_one(
        {"session_id": sid},
        {
            "$setOnInsert": {
                "session_id": sid,
                "sector": sector,
                "created_at": now,
            },
            "$set": {"updated_at": now, "last_sector": sector},
        },
        upsert=True,
    )
    return sid


def save_message(
    session_id: str,
    role: str,
    content: str,
    sources: list[dict[str, Any]] | None = None,
    sector: str | None = None,
) -> str:
    """Persist a user or assistant message in MongoDB and return its inserted ID."""
    db = get_db()
    now = datetime.now(timezone.utc)
    create_session(sector=sector or "all", session_id=session_id)
    doc = {
        "session_id": session_id,
        "role": role,
        "content": content,
        "sources": sources or [],
        "sector": sector,
        "created_at": now,
    }
    res = db["messages"].insert_one(doc)
    return str(res.inserted_id)


def get_session_history(session_id: str, limit: int = 50) -> list[dict[str, Any]]:
    """Retrieve chronological chat messages for a given session_id."""
    db = get_db()
    cursor = (
        db["messages"]
        .find({"session_id": session_id}, {"_id": 0})
        .sort("created_at", ASCENDING)
        .limit(limit)
    )
    history: list[dict[str, Any]] = []
    for doc in cursor:
        if isinstance(doc.get("created_at"), datetime):
            doc["created_at"] = doc["created_at"].isoformat()
        history.append(doc)
    return history


def log_upload(filename: str, sector: str, chunk_count: int) -> str:
    """Record a PDF upload event in upload_logs and return its inserted ID."""
    db = get_db()
    doc = {
        "filename": filename,
        "sector": sector,
        "chunk_count": chunk_count,
        "created_at": datetime.now(timezone.utc),
    }
    res = db["upload_logs"].insert_one(doc)
    return str(res.inserted_id)


def delete_session_data(session_id: str) -> None:
    """Helper to remove a session and its messages (useful for test cleanup)."""
    db = get_db()
    db["messages"].delete_many({"session_id": session_id})
    db["sessions"].delete_many({"session_id": session_id})
