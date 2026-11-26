"""Phase 5 verification script: test RAGEngine end-to-end including out-of-scope edge case."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from database.mongo_client import delete_session_data, get_session_history
from rag.engine import RAGEngine


def main() -> int:
    print("=== Phase 5 RAG Engine Verification ===")
    engine = RAGEngine()

    # 1. Grounded GymSpot query
    res1 = engine.answer(
        query="How does the Referral Program work for Coaches and Gyms, and what are the default percentages?",
        sector="platform_governance",
    )
    sid = res1["session_id"]
    print(f"\n[Test 1 - Grounded Query] Session: {sid}")
    print(f"Answer:\n{res1['answer']}")
    print(f"Sources count: {len(res1['sources'])}")
    assert len(res1["sources"]) > 0, "Expected at least 1 source chunk"
    assert res1["answer"], "Expected non-empty answer"

    # 2. Out-of-scope edge case
    res2 = engine.answer(
        query="How do I bake a chocolate cake with strawberries?",
        sector="gyms_coaches_marketplace",
        session_id=sid,
    )
    print(f"\n[Test 2 - Out-of-Scope Edge Case] Sources count: {len(res2['sources'])}")
    print(f"Answer: {res2['answer']}")
    assert len(res2["sources"]) == 0, "Expected 0 sources for unrelated query"

    # 3. Verify MongoDB recorded all 4 messages (2 user + 2 assistant)
    history = get_session_history(sid)
    print(f"\n[OK] MongoDB session history messages: {len(history)}")
    assert len(history) == 4, f"Expected 4 messages in history, got {len(history)}"

    # Clean up test session
    delete_session_data(sid)
    print(f"[OK] Cleaned up test session {sid}")
    print("\nPHASE 5 VERIFICATION PASSED!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
