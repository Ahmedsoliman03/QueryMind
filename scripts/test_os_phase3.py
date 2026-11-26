"""Verify Phase 3 Open-Source Pluggable Storage Adapters (Local + SQLite + Registry)."""

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from stores.local_vector_store import LocalVectorStore
from stores.sql_history_store import SQLHistoryStore
from stores.registry import get_history_store, get_vector_store, register_vector_store
from embeddings.embedder import generate_embedding


def main() -> int:
    print("=== Open-Source Phase 3 Pluggable Stores Verification ===")

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)

        # 1. Test LocalVectorStore (Zero external accounts)
        vec_store = LocalVectorStore(persist_path=tmp / "vectors.json")
        vec_store.ensure_collection()
        v1 = generate_embedding("Monthly gym membership costs $30")
        v2 = generate_embedding("Return policy allows refunds within 14 days")
        count = vec_store.upsert(
            [v1, v2],
            [
                {"item_id": "1", "sector": "pricing", "source_file": "doc.pdf", "chunk_index": 0, "content": "Monthly gym membership costs $30"},
                {"item_id": "2", "sector": "policies", "source_file": "doc.pdf", "chunk_index": 1, "content": "Return policy allows refunds within 14 days"},
            ],
        )
        assert count == 2 and vec_store.count() == 2
        hits = vec_store.search(generate_embedding("How much is the monthly plan?"), sector_filter="pricing", top_k=2)
        assert len(hits) == 1 and hits[0]["sector"] == "pricing"
        assert len(vec_store.list_sectors()) == 2
        print("[OK] LocalVectorStore (upsert, search, sector filter, list_sectors) passed")

        # 2. Test SQLHistoryStore with SQLite (Zero external accounts)
        hist_store = SQLHistoryStore(db_url=f"sqlite:///{(tmp / 'hist.db').as_posix()}")
        hist_store.ensure_indexes()
        sid = hist_store.create_session(sector="pricing")
        hist_store.save_message(sid, "user", "Price?", sector="pricing")
        hist_store.save_message(sid, "assistant", "$30/month", sources=[{"item_id": "1"}], sector="pricing")
        hist_store.log_upload("doc.pdf", "pricing", 2)
        msgs = hist_store.get_session_history(sid)
        assert len(msgs) == 2 and msgs[1]["sources"][0]["item_id"] == "1"
        hist_store.delete_session_data(sid)
        assert len(hist_store.get_session_history(sid)) == 0
        print("[OK] SQLHistoryStore (SQLite CRUD & cleanup) passed")

        # 3. Test Plugin Registry
        register_vector_store("custom_demo", lambda: vec_store)
        assert get_vector_store() is not None
        assert get_history_store() is not None
        print("[OK] Plugin Registry verified")
        hist_store.engine.dispose()

    print("\nOPEN-SOURCE PHASE 3 VERIFICATION PASSED!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
