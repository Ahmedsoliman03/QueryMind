"""End-to-end PDF ingestion pipeline: Parse -> Chunk -> (Auto-Sector) -> Embed -> Upsert."""

from pathlib import Path
from typing import Any

from config import settings
from embeddings.embedder import generate_batch_embeddings
from ingestion.chunker import extract_structured_items
from ingestion.pdf_parser import extract_text_from_pdf
from ingestion.sector_classifier import discover_and_assign_sectors
from stores.registry import get_vector_store


def ingest_pdf(
    file_path: str | Path,
    sector_override: str | None = "auto",
    visitor_id: str | None = None,
) -> dict[str, Any]:
    """Parse a PDF, assign or auto-discover sectors, embed, and upsert all chunks."""
    path = Path(file_path)
    pages = extract_text_from_pdf(path)
    items = extract_structured_items(pages)
    if not items:
        return {
            "filename": path.name,
            "pages_parsed": len(pages),
            "chunks_indexed": 0,
            "sectors": [],
        }

    normalized_sector = (sector_override or "auto").strip()
    untagged = [it for it in items if not it.get("sector")]

    if untagged:
        if normalized_sector.lower() in ("auto", ""):
            discover_and_assign_sectors(untagged)
        else:
            for it in untagged:
                it["sector"] = normalized_sector

    texts = [item["content"] for item in items]
    vectors = generate_batch_embeddings(texts)

    import time

    now_ts = int(time.time())
    payloads = [
        {
            "item_id": item["item_id"],
            "content": item["content"],
            "sector": item["sector"],
            "source_file": item["source_file"],
            "chunk_index": item["chunk_index"],
            "indexed_at": now_ts,
            **({"visitor_id": visitor_id, "is_playground": True} if visitor_id else {}),
        }
        for item in items
    ]

    store = get_vector_store()
    store.ensure_collection()
    indexed = store.upsert(vectors, payloads)
    unique_sectors = sorted({p["sector"] for p in payloads})

    return {
        "filename": path.name,
        "pages_parsed": len(pages),
        "chunks_indexed": indexed,
        "sectors": unique_sectors,
    }
