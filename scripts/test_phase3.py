"""Phase 3 verification script: test embeddings, ingest 1,000 items to Qdrant, test search."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config import settings
from database.qdrant_client import get_collection_count, search_vectors
from embeddings.embedder import generate_embedding
from ingestion.ingest_pipeline import ingest_pdf

PDF_PATH = Path(__file__).resolve().parent.parent / "data" / "gymspot_business_dataset.pdf"


def main() -> int:
    print("=== Phase 3 Embeddings & Qdrant Verification ===")

    sample_vec = generate_embedding("How do gyms hire coaches on GymSpot?")
    print(f"[OK] Sample embedding generated. Dimension: {len(sample_vec)}")
    assert len(sample_vec) == 384, f"Expected 384 dims, got {len(sample_vec)}"

    print(f"Ingesting {PDF_PATH.name} into Qdrant collection '{settings.QDRANT_COLLECTION}'...")
    summary = ingest_pdf(PDF_PATH)
    print(f"[OK] Ingestion summary: {summary}")

    total_points = get_collection_count(settings.QDRANT_COLLECTION)
    print(f"[OK] Qdrant collection '{settings.QDRANT_COLLECTION}' points count: {total_points}")
    assert total_points >= 1000, f"Expected >= 1000 points, got {total_points}"

    # Test filtered search across each of the 3 sectors
    queries = [
        ("gyms_coaches_marketplace", "How does a gym verify its business license and post a coaching job?"),
        ("client_fitness_community", "How does the weight tracker and body map work for clients?"),
        ("platform_governance", "What happens when a user is banned or uploads an SVG image?"),
    ]
    for sector, query in queries:
        q_vec = generate_embedding(query)
        hits = search_vectors(q_vec, sector_filter=sector, top_k=3)
        print(f"\n[Search] Sector={sector} | Query='{query}'")
        assert len(hits) == 3, f"Expected 3 hits for {sector}, got {len(hits)}"
        for i, h in enumerate(hits, 1):
            assert h["sector"] == sector, f"Sector filter leaked: {h['sector']} != {sector}"
            print(f"  #{i} (score={h['score']}, id={h['item_id']}): {h['content'][:110]}...")

    print("\nPHASE 3 VERIFICATION PASSED!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
