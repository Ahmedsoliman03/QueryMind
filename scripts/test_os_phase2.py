"""Verify Phase 2 Open-Source features: /api/config, /api/sectors, auto-sector discovery, API key guard."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi.testclient import TestClient
from config import settings
from ingestion.sector_classifier import discover_and_assign_sectors
from main import app


def main() -> int:
    print("=== Open-Source Phase 2 Verification ===")

    # 1. Test Auto-Sector Discovery on raw unlabelled chunks
    sample_items = [
        {"content": "Our standard monthly plan costs $29 and includes unlimited API calls."},
        {"content": "Shipping takes 2-3 business days across Cairo and Alexandria."},
        {"content": "Customers can return unused items within 14 days for a full refund."},
        {"content": "Enterprise plans include dedicated support and custom SLA."},
    ]
    detected = discover_and_assign_sectors(sample_items)
    print(f"[OK] Auto-Sector Discovery detected: {detected}")
    assert len(detected) >= 1 and all(it.get("sector") for it in sample_items)

    with TestClient(app) as client:
        # 2. Test GET /api/config
        r_cfg = client.get("/api/config")
        assert r_cfg.status_code == 200, r_cfg.text
        cfg = r_cfg.json()
        print(f"[OK] GET /api/config -> business={cfg['business_name']}, stores={cfg['vector_store']}/{cfg['history_store']}")

        # 3. Test GET /api/sectors
        r_sec = client.get("/api/sectors")
        assert r_sec.status_code == 200, r_sec.text
        sec_data = r_sec.json()
        print(f"[OK] GET /api/sectors -> {sec_data}")
        assert sec_data["total_chunks"] >= 1000

        # 4. Test optional API_ACCESS_KEY guard
        orig_key = settings.API_ACCESS_KEY
        try:
            settings.API_ACCESS_KEY = "secret-test-key"
            assert client.get("/api/config").status_code == 401
            assert client.get("/api/config", headers={"X-API-Key": "secret-test-key"}).status_code == 200
            print("[OK] API_ACCESS_KEY guard verified (401 without key, 200 with valid key)")
        finally:
            settings.API_ACCESS_KEY = orig_key

    print("\nOPEN-SOURCE PHASE 2 VERIFICATION PASSED!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
