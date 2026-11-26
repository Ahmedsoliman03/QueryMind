"""Phase 1 connection verification script for Qdrant, MongoDB, and Gemini."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config import settings


def test_qdrant() -> bool:
    """Verify Qdrant Cloud connectivity."""
    from qdrant_client import QdrantClient

    client = QdrantClient(url=settings.QDRANT_URL, api_key=settings.QDRANT_API_KEY, timeout=15)
    collections = client.get_collections()
    names = [c.name for c in collections.collections]
    print(f"[OK] Qdrant connected! Existing collections: {names}")
    return True


def test_mongodb() -> bool:
    """Verify MongoDB Atlas connectivity."""
    from pymongo import MongoClient

    client = MongoClient(settings.MONGODB_URI, serverSelectionTimeoutMS=15000)
    client.admin.command("ping")
    db = client[settings.MONGODB_DB]
    print(f"[OK] MongoDB connected! Database: {db.name}")
    return True


def test_gemini() -> bool:
    """Verify Google Gemini API connectivity with configured Flash-Lite model."""
    from google import genai

    client = genai.Client(api_key=settings.GEMINI_API_KEY)
    response = client.models.generate_content(
        model=settings.GEMINI_MODEL,
        contents="Reply with exactly one word: READY",
    )
    text = (response.text or "").strip()
    print(f"[OK] Gemini ({settings.GEMINI_MODEL}) connected! Response: {text}")
    return True


def main() -> int:
    print("=== Phase 1 Connection Verification ===")
    results = {}
    for name, fn in [("Qdrant", test_qdrant), ("MongoDB", test_mongodb), ("Gemini", test_gemini)]:
        try:
            results[name] = fn()
        except Exception as exc:
            print(f"[FAIL] {name}: {exc}")
            results[name] = False

    if all(results.values()):
        print("\nALL CONNECTIONS VERIFIED SUCCESSFULLY!")
        return 0
    print("\nSOME CONNECTIONS FAILED. Check errors above.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
