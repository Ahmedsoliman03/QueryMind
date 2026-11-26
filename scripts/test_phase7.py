"""Phase 7 verification script: verify static UI files and serving via FastAPI."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi.testclient import TestClient
from main import app


def main() -> int:
    print("=== Phase 7 Frontend UI Verification ===")
    with TestClient(app) as client:
        r_index = client.get("/")
        assert r_index.status_code == 200
        assert "GymSpot Knowledge Assistant" in r_index.text
        print("[OK] GET / serves static/index.html")

        r_css = client.get("/static/style.css")
        assert r_css.status_code == 200
        assert "--accent" in r_css.text
        print("[OK] GET /static/style.css -> 200 OK")

        r_js = client.get("/static/app.js")
        assert r_js.status_code == 200
        assert "/api/upload-pdf/" in r_js.text and "/api/chat/" in r_js.text
        print("[OK] GET /static/app.js -> 200 OK")

    print("\nPHASE 7 VERIFICATION PASSED!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
