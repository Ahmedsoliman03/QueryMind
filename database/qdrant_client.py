"""Qdrant Cloud vector database client wrapper."""

import uuid
from typing import Any

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    FieldCondition,
    Filter,
    FilterSelector,
    MatchValue,
    PayloadSchemaType,
    PointStruct,
    Range,
    VectorParams,
)

from config import settings


def get_qdrant_client() -> QdrantClient:
    """Create a configured QdrantClient instance."""
    return QdrantClient(
        url=settings.QDRANT_URL,
        api_key=settings.QDRANT_API_KEY,
        timeout=60,
    )


def create_collection(
    collection_name: str = settings.QDRANT_COLLECTION,
    vector_size: int = settings.VECTOR_SIZE,
) -> None:
    """Ensure the Qdrant collection and sector payload index exist."""
    client = get_qdrant_client()
    existing = {c.name for c in client.get_collections().collections}
    if collection_name not in existing:
        client.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
        )
    client.create_payload_index(
        collection_name=collection_name,
        field_name="sector",
        field_schema=PayloadSchemaType.KEYWORD,
    )
    client.create_payload_index(
        collection_name=collection_name,
        field_name="visitor_id",
        field_schema=PayloadSchemaType.KEYWORD,
    )
    client.create_payload_index(
        collection_name=collection_name,
        field_name="is_playground",
        field_schema=PayloadSchemaType.BOOL,
    )
    client.create_payload_index(
        collection_name=collection_name,
        field_name="indexed_at",
        field_schema=PayloadSchemaType.INTEGER,
    )
    client.create_payload_index(
        collection_name=collection_name,
        field_name="visitor_id",
        field_schema=PayloadSchemaType.KEYWORD,
    )
    client.create_payload_index(
        collection_name=collection_name,
        field_name="is_playground",
        field_schema=PayloadSchemaType.BOOL,
    )
    client.create_payload_index(
        collection_name=collection_name,
        field_name="indexed_at",
        field_schema=PayloadSchemaType.INTEGER,
    )
    client.create_payload_index(
        collection_name=collection_name,
        field_name="visitor_id",
        field_schema=PayloadSchemaType.KEYWORD,
    )
    client.create_payload_index(
        collection_name=collection_name,
        field_name="is_playground",
        field_schema=PayloadSchemaType.BOOL,
    )
    client.create_payload_index(
        collection_name=collection_name,
        field_name="indexed_at",
        field_schema=PayloadSchemaType.INTEGER,
    )


def upsert_vectors(
    vectors: list[list[float]],
    payloads: list[dict[str, Any]],
    collection_name: str = settings.QDRANT_COLLECTION,
    batch_size: int = 100,
) -> int:
    """Upsert vectors and payloads into Qdrant in batches using deterministic UUIDs."""
    if len(vectors) != len(payloads):
        raise ValueError("vectors and payloads must have the same length")
    if not vectors:
        return 0

    client = get_qdrant_client()
    total = 0
    for start in range(0, len(vectors), batch_size):
        batch_vecs = vectors[start : start + batch_size]
        batch_payloads = payloads[start : start + batch_size]
        points = []
        for vec, payload in zip(batch_vecs, batch_payloads):
            key = f"{payload.get('visitor_id', '')}:{payload.get('source_file', '')}:{payload.get('item_id', '')}:{payload.get('chunk_index', 0)}"
            point_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, key))
            points.append(PointStruct(id=point_id, vector=vec, payload=payload))
        client.upsert(collection_name=collection_name, points=points, wait=True)
        total += len(points)
    return total


def search_vectors(
    query_vector: list[float],
    sector_filter: str | None = None,
    top_k: int = 5,
    collection_name: str = settings.QDRANT_COLLECTION,
    visitor_id: str | None = None,
) -> list[dict[str, Any]]:
    """Search Qdrant for the most similar chunks, optionally filtered by sector and visitor_id."""
    client = get_qdrant_client()
    conditions = []
    if sector_filter and sector_filter.lower() != "all":
        conditions.append(FieldCondition(key="sector", match=MatchValue(value=sector_filter)))
    if visitor_id:
        conditions.append(FieldCondition(key="visitor_id", match=MatchValue(value=visitor_id)))
    q_filter = Filter(must=conditions) if conditions else None

    response = client.query_points(
        collection_name=collection_name,
        query=query_vector,
        query_filter=q_filter,
        limit=top_k,
        with_payload=True,
    )

    results: list[dict[str, Any]] = []
    for point in response.points:
        payload = point.payload or {}
        results.append(
            {
                "score": round(float(point.score), 4),
                "item_id": payload.get("item_id"),
                "sector": payload.get("sector"),
                "source_file": payload.get("source_file"),
                "chunk_index": payload.get("chunk_index"),
                "content": payload.get("content", ""),
            }
        )
    return results


def get_collection_count(collection_name: str = settings.QDRANT_COLLECTION) -> int:
    """Return total indexed point count in the collection."""
    client = get_qdrant_client()
    info = client.get_collection(collection_name=collection_name)
    return int(info.points_count or 0)


def list_sectors(
    collection_name: str = settings.QDRANT_COLLECTION,
    visitor_id: str | None = None,
) -> list[dict[str, Any]]:
    """Return all unique sectors and their chunk counts from Qdrant."""
    client = get_qdrant_client()
    existing = {c.name for c in client.get_collections().collections}
    if collection_name not in existing:
        return []

    q_filter = (
        Filter(must=[FieldCondition(key="visitor_id", match=MatchValue(value=visitor_id))])
        if visitor_id
        else None
    )

    counts: dict[str, int] = {}
    offset = None
    while True:
        points, next_offset = client.scroll(
            collection_name=collection_name,
            scroll_filter=q_filter,
            limit=250,
            offset=offset,
            with_payload=["sector"],
            with_vectors=False,
        )
        for pt in points:
            sec = str((pt.payload or {}).get("sector") or "general")
            counts[sec] = counts.get(sec, 0) + 1
        if next_offset is None:
            break
        offset = next_offset

    return [{"name": k, "count": v} for k, v in sorted(counts.items())]


def cleanup_expired_playground_vectors(
    collection_name: str = settings.QDRANT_COLLECTION,
    max_age_hours: int = 24,
) -> None:
    """Delete playground visitor vectors older than max_age_hours."""
    import time

    client = get_qdrant_client()
    existing = {c.name for c in client.get_collections().collections}
    if collection_name not in existing:
        return
    cutoff = int(time.time()) - (max_age_hours * 3600)
    client.delete(
        collection_name=collection_name,
        points_selector=FilterSelector(
            filter=Filter(
                must=[
                    FieldCondition(key="is_playground", match=MatchValue(value=True)),
                    FieldCondition(key="indexed_at", range=Range(lt=cutoff)),
                ]
            )
        ),
        wait=True,
    )
