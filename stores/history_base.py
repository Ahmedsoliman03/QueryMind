"""Abstract base interface for all Chat History & Upload Log Store adapters."""

from abc import ABC, abstractmethod
from typing import Any


class HistoryStore(ABC):
    """Interface that any built-in or custom History DB adapter must implement."""

    @abstractmethod
    def ensure_indexes(self) -> None:
        """Create required tables/collections/indexes."""

    @abstractmethod
    def create_session(self, sector: str = "all", session_id: str | None = None) -> str:
        """Create or touch a chat session and return session_id."""

    @abstractmethod
    def save_message(
        self,
        session_id: str,
        role: str,
        content: str,
        sources: list[dict[str, Any]] | None = None,
        sector: str = "all",
    ) -> str:
        """Persist a chat message and return its record ID."""

    @abstractmethod
    def get_session_history(self, session_id: str, limit: int = 50) -> list[dict[str, Any]]:
        """Return chronological messages for session_id."""

    @abstractmethod
    def log_upload(self, filename: str, sector: str, chunk_count: int) -> str:
        """Log a PDF ingestion event and return its record ID."""

    @abstractmethod
    def delete_session_data(self, session_id: str) -> None:
        """Delete a session and all of its messages."""
