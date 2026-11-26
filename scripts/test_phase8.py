"""Phase 8 end-to-end verification: Postman JSON, sector isolation, Arabic+English RAG, history, concurrency."""

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi.testclient import TestClient
from config import settings
from database.mongo_client import delete_session_data, get_db
from database.qdrant_client import get_collection_count
from main import app

POSTMAN_PATH = Path(__file__).resolve().parent.parent / "postman" / "RAG_System.postman_collection.json"


def main() -> int:
    print("=== Phase 8 End-to-End Verification ===")

    # 1. Validate Postman Collection JSON
    postman_data = json.loads(POSTMAN_PATH.read_text(encoding="utf-8"))
    assert postman_data["info"]["name"] == "GymSpot RAG Chatbot API"
    assert len(postman_data["item"]) == 5
    print(f"[OK] Postman collection valid ({len(postman_data['item'])} requests)")

    # 2. Verify Qdrant & MongoDB state
    qdrant_count = get_collection_count(settings.QDRANT_COLLECTION)
    assert qdrant_count >= 1000, f"Expected >= 1000 vectors in Qdrant, got {qdrant_count}"
    print(f"[OK] Qdrant '{settings.QDRANT_COLLECTION}' points: {qdrant_count}")

    mongo_collections = get_db().list_collection_names()
    print(f"[OK] MongoDB collections: {mongo_collections}")

    with TestClient(app) as client:
        # 3. English + Arabic RAG queries + History
        r1 = client.post(
            "/api/chat/",
            json={
                "query": "How do Gyms hire Coaches on GymSpot?",
                "sector": "gyms_coaches_marketplace",
            },
        )
        assert r1.status_code == 200, r1.text
        d1 = r1.json()
        sid = d1["session_id"]
        assert len(d1["sources"]) > 0
        assert all(s["sector"] == "gyms_coaches_marketplace" for s in d1["sources"])
        print(f"[OK] English query + sector isolation verified (sources={len(d1['sources'])})")

        r2 = client.post(
            "/api/chat/",
            json={
                "query": "اشرحلي هستفاد ايه كجيم",
                "sector": "gyms_coaches_marketplace",
                "session_id": sid,
            },
        )
        assert r2.status_code == 200, r2.text
        d2 = r2.json()
        assert len(d2["sources"]) > 0
        print(f"[OK] Arabic query verified (sources={len(d2['sources'])})")

        # 4. History retrieval
        r_hist = client.get(f"/api/history/{sid}")
        assert r_hist.status_code == 200
        assert len(r_hist.json()["messages"]) == 4
        print("[OK] History endpoint returned all 4 persisted messages")

        # 5. Concurrent health/history load test (10 parallel requests)
        def hit_history(_: int) -> int:
            return client.get(f"/api/history/{sid}").status_code

        with ThreadPoolExecutor(max_workers=10) as pool:
            statuses = list(pool.map(hit_history, range(10)))
        assert all(s == 200 for s in statuses), f"Concurrent statuses: {statuses}"
        print("[OK] 10 concurrent requests passed with 200 OK")

        delete_session_data(sid)
        print(f"[OK] Cleaned up test session {sid}")

    print("\nPHASE 8 VERIFICATION PASSED!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
