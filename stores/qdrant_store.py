"""Qdrant Cloud / Self-Hosted VectorStore adapter."""

from typing import Any
from config import settings
from database.qdrant_client import (
    cleanup_expired_playground_vectors,
    create_collection,
    get_collection_count,
    list_sectors,
    search_vectors,
    upsert_vectors,
)
from stores.vector_base import VectorStore


class QdrantVectorStore(VectorStore):
    """VectorStore implementation backed by Qdrant."""

    def __init__(self, collection_name: str | None = None) -> None:
        self.collection_name = collection_name or settings.QDRANT_COLLECTION

    def ensure_collection(self) -> None:
        create_collection(self.collection_name, settings.VECTOR_SIZE)

    def upsert(self, vectors: list[list[float]], payloads: list[dict[str, Any]]) -> int:
        return upsert_vectors(vectors, payloads, collection_name=self.collection_name)

    def search(
        self,
        query_vector: list[float],
        sector_filter: str | None = None,
        top_k: int = 8,
        visitor_id: str | None = None,
    ) -> list[dict[str, Any]]:
        return search_vectors(
            query_vector=query_vector,
            sector_filter=sector_filter,
            top_k=top_k,
            collection_name=self.collection_name,
            visitor_id=visitor_id,
        )

    def list_sectors(self, visitor_id: str | None = None) -> list[dict[str, Any]]:
        return list_sectors(self.collection_name, visitor_id=visitor_id)

    def count(self) -> int:
        return get_collection_count(self.collection_name)

    def cleanup_expired(self, max_age_hours: int = 24) -> int:
        cleanup_expired_playground_vectors(self.collection_name, max_age_hours=max_age_hours)
        return 0
