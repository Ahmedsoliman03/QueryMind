"""Phase 2 verification script: parse PDF, verify 1,000 items & sector distribution."""

import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ingestion.pdf_parser import extract_text_from_pdf
from ingestion.chunker import extract_structured_items, chunk_text

PDF_PATH = Path(__file__).resolve().parent.parent / "data" / "gymspot_business_dataset.pdf"


def main() -> int:
    print("=== Phase 2 PDF Parsing & Chunking Verification ===")
    pages = extract_text_from_pdf(PDF_PATH)
    print(f"[OK] Extracted {len(pages)} pages from {PDF_PATH.name}")

    items = extract_structured_items(pages)
    print(f"[OK] Extracted {len(items)} structured items/chunks")

    sector_counts = Counter(item["sector"] for item in items)
    print(f"[OK] Sector distribution: {dict(sector_counts)}")

    word_counts = [len(item["content"].split()) for item in items]
    print(
        f"[OK] Word count stats -> min: {min(word_counts)}, max: {max(word_counts)}, "
        f"avg: {sum(word_counts) / len(word_counts):.1f}"
    )

    print("\n--- Sample Items ---")
    for sample_idx in [0, 349, 350, 699, 700, 999]:
        if sample_idx < len(items):
            print(f"  [{sample_idx + 1}] {items[sample_idx]['content'][:140]}...")

    # Also test sliding-window chunker on sample raw text
    sw_chunks = chunk_text(" ".join(["word"] * 1200), chunk_size=500, overlap=50)
    print(f"\n[OK] Sliding-window fallback test (1200 words -> {len(sw_chunks)} chunks)")

    assert len(items) == 1000, f"Expected 1000 items, got {len(items)}"
    assert sector_counts["gyms_coaches_marketplace"] == 350
    assert sector_counts["client_fitness_community"] == 350
    assert sector_counts["platform_governance"] == 300
    print("\nPHASE 2 VERIFICATION PASSED!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
