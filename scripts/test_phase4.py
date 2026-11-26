"""Phase 4 verification script: test MongoDB collections, indexes, and CRUD functions."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from database.mongo_client import (
    create_session,
    delete_session_data,
    ensure_indexes,
    get_db,
    get_session_history,
    log_upload,
    save_message,
)


def main() -> int:
    print("=== Phase 4 MongoDB Integration Verification ===")
    ensure_indexes()
    db = get_db()
    print(f"[OK] Connected to DB '{db.name}'. Collections: {db.list_collection_names()}")

    # 1. Test create_session + save_message + get_session_history
    sid = create_session(sector="gyms_coaches_marketplace")
    print(f"[OK] Created test session: {sid}")

    msg1_id = save_message(
        session_id=sid,
        role="user",
        content="How do gyms post coaching jobs?",
        sector="gyms_coaches_marketplace",
    )
    msg2_id = save_message(
        session_id=sid,
        role="assistant",
        content="Gyms publish coaching vacancies with title, location, salary, and specialization.",
        sources=[{"item_id": "GS-0016", "source_file": "gymspot_business_dataset.pdf"}],
        sector="gyms_coaches_marketplace",
    )
    print(f"[OK] Saved messages: {msg1_id}, {msg2_id}")

    history = get_session_history(sid)
    assert len(history) == 2, f"Expected 2 messages, got {len(history)}"
    assert history[0]["role"] == "user"
    assert history[1]["role"] == "assistant"
    assert len(history[1]["sources"]) == 1
    print(f"[OK] Retrieved {len(history)} messages from history")

    # 2. Test log_upload
    upload_id = log_upload("gymspot_business_dataset.pdf", "all", 1000)
    print(f"[OK] Logged initial dataset upload: {upload_id}")

    # Clean up temporary test session so DB stays tidy
    delete_session_data(sid)
    print(f"[OK] Cleaned up temporary test session {sid}")
    print(f"[OK] Final collections in '{db.name}': {db.list_collection_names()}")

    print("\nPHASE 4 VERIFICATION PASSED!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
