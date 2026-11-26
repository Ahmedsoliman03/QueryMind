"""MongoDB Atlas / Self-Hosted HistoryStore adapter."""

from typing import Any
from database.mongo_client import (
    create_session,
    delete_session_data,
    ensure_indexes,
    get_session_history,
    log_upload,
    save_message,
)
from stores.history_base import HistoryStore


class MongoHistoryStore(HistoryStore):
    """HistoryStore implementation backed by MongoDB."""

    def ensure_indexes(self) -> None:
        ensure_indexes()

    def create_session(self, sector: str = "all", session_id: str | None = None) -> str:
        return create_session(sector=sector, session_id=session_id)

    def save_message(
        self,
        session_id: str,
        role: str,
        content: str,
        sources: list[dict[str, Any]] | None = None,
        sector: str = "all",
    ) -> str:
        return save_message(
            session_id=session_id,
            role=role,
            content=content,
            sources=sources,
            sector=sector,
        )

    def get_session_history(self, session_id: str, limit: int = 50) -> list[dict[str, Any]]:
        return get_session_history(session_id=session_id, limit=limit)

    def log_upload(self, filename: str, sector: str, chunk_count: int) -> str:
        return log_upload(filename=filename, sector=sector, chunk_count=chunk_count)

    def delete_session_data(self, session_id: str) -> None:
        delete_session_data(session_id=session_id)
