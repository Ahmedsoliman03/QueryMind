"""Phase 6 verification script: test all FastAPI endpoints via TestClient."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi.testclient import TestClient
from database.mongo_client import delete_session_data
from main import app


def main() -> int:
    print("=== Phase 6 FastAPI Endpoints Verification ===")
    with TestClient(app) as client:
        # 1. Health & Docs
        r_health = client.get("/health")
        assert r_health.status_code == 200, r_health.text
        print(f"[OK] GET /health -> {r_health.json()}")

        r_docs = client.get("/docs")
        assert r_docs.status_code == 200
        print("[OK] GET /docs (Swagger UI) -> 200 OK")

        r_root = client.get("/")
        assert r_root.status_code == 200
        print("[OK] GET / -> 200 OK")

        # 2. POST /api/chat/
        r_chat = client.post(
            "/api/chat/",
            json={
                "query": "How do Coaches apply for Gym jobs on GymSpot?",
                "sector": "gyms_coaches_marketplace",
            },
        )
        assert r_chat.status_code == 200, r_chat.text
        chat_data = r_chat.json()
        sid = chat_data["session_id"]
        assert len(chat_data["sources"]) > 0
        print(f"[OK] POST /api/chat/ -> session={sid}, sources={len(chat_data['sources'])}")
        print(f"     Answer preview: {chat_data['answer'][:140]}...")

        # 3. GET /api/history/{session_id}
        r_hist = client.get(f"/api/history/{sid}")
        assert r_hist.status_code == 200, r_hist.text
        hist_data = r_hist.json()
        assert len(hist_data["messages"]) == 2
        print(f"[OK] GET /api/history/{sid} -> {len(hist_data['messages'])} messages")

        # 4. POST /api/upload-pdf/ validation error check (non-PDF file -> 400)
        r_bad_upload = client.post(
            "/api/upload-pdf/",
            data={"sector": "gyms_coaches_marketplace"},
            files={"file": ("notes.txt", b"hello", "text/plain")},
        )
        assert r_bad_upload.status_code == 400
        print("[OK] POST /api/upload-pdf/ rejects non-PDF with 400")

        # Clean up test session
        delete_session_data(sid)
        print(f"[OK] Cleaned up test session {sid}")

    print("\nPHASE 6 VERIFICATION PASSED!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
