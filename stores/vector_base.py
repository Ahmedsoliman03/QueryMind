"""Abstract base interface for all Vector Store adapters."""

from abc import ABC, abstractmethod
from typing import Any


class VectorStore(ABC):
    """Interface that any built-in or custom Vector DB adapter must implement."""

    @abstractmethod
    def ensure_collection(self) -> None:
        """Create the collection/index if it does not exist."""

    @abstractmethod
    def upsert(self, vectors: list[list[float]], payloads: list[dict[str, Any]]) -> int:
        """Store or update vectors with metadata payloads; return count upserted."""

    @abstractmethod
    def search(
        self,
        query_vector: list[float],
        sector_filter: str | None = None,
        top_k: int = 8,
        visitor_id: str | None = None,
    ) -> list[dict[str, Any]]:
        """Return top-k matching chunks with score and payload fields."""

    @abstractmethod
    def list_sectors(self, visitor_id: str | None = None) -> list[dict[str, Any]]:
        """Return list of {'name': str, 'count': int} for all indexed sectors."""

    @abstractmethod
    def count(self) -> int:
        """Return total number of indexed vectors."""

    def cleanup_expired(self, max_age_hours: int = 24) -> int:
        """Optional hook to purge expired playground vectors older than max_age_hours."""
        return 0
