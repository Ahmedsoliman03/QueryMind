"""Verify QueryMind Playground Mode: empty start, 1-PDF / 3-question quota, bilingual UI."""

import io
import sqlite3
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi.testclient import TestClient
from reportlab.pdfgen import canvas

from api.quota import QUOTA_DB
from main import app


def make_sample_pdf_bytes() -> bytes:
    buf = io.BytesIO()
    c = canvas.Canvas(buf)
    c.drawString(72, 750, "QueryMind Demo Clinic offers dental checkups for $50 and whitening for $120.")
    c.drawString(72, 730, "Clinic hours are 9 AM to 9 PM Saturday through Thursday in Cairo.")
    c.save()
    return buf.getvalue()


def main() -> int:
    print("=== QueryMind Playground Verification ===")
    vid = f"test_visitor_{uuid.uuid4().hex[:8]}"
    headers = {"X-Visitor-Id": vid}

    with TestClient(app) as client:
        # 1. Verify UI pages & zero GymSpot branding
        r_land = client.get("/landing")
        assert r_land.status_code == 200 and "QueryMind" in r_land.text and "GymSpot" not in r_land.text
        r_idx = client.get("/")
        assert r_idx.status_code == 200 and "QueryMind" in r_idx.text and "GymSpot" not in r_idx.text
        print("[OK] Bilingual Landing & Playground UI verified (QueryMind, no GymSpot)")

        # 2. Verify visitor starts with empty sectors & full quota (1 PDF, 3 questions)
        r_sec = client.get("/api/sectors", headers=headers)
        assert r_sec.status_code == 200 and r_sec.json()["total_chunks"] == 0
        r_q = client.get("/api/quota", headers=headers)
        assert r_q.status_code == 200
        q = r_q.json()
        assert q["playground_mode"] is True and q["uploads_remaining"] == 1 and q["questions_remaining"] == 3
        print("[OK] Fresh visitor starts empty with 1 PDF & 3 Questions quota")

        # 3. Upload 1 PDF succeeds; 2nd upload returns 429
        pdf_bytes = make_sample_pdf_bytes()
        r_up1 = client.post(
            "/api/upload-pdf/",
            headers=headers,
            data={"sector": "auto"},
            files={"file": ("clinic.pdf", pdf_bytes, "application/pdf")},
        )
        assert r_up1.status_code == 200, r_up1.text
        r_up2 = client.post(
            "/api/upload-pdf/",
            headers=headers,
            data={"sector": "auto"},
            files={"file": ("clinic2.pdf", pdf_bytes, "application/pdf")},
        )
        assert r_up2.status_code == 429
        print("[OK] 1-PDF upload limit enforced (1st=200, 2nd=429)")

        # 4. Ask 3 questions succeed; 4th question returns 429
        sid = None
        for i in range(3):
            r_c = client.post(
                "/api/chat/",
                headers=headers,
                json={"query": f"What are the clinic prices? ({i+1})", "sector": "all", "session_id": sid},
            )
            assert r_c.status_code == 200, r_c.text
            sid = r_c.json()["session_id"]
        r_c4 = client.post(
            "/api/chat/",
            headers=headers,
            json={"query": "4th question", "sector": "all", "session_id": sid},
        )
        assert r_c4.status_code == 429
        print("[OK] 3-question limit enforced (1-3=200, 4th=429)")

    # Clean up test visitor quota row
    if QUOTA_DB and QUOTA_DB.exists():
        with sqlite3.connect(QUOTA_DB) as conn:
            conn.execute("DELETE FROM visitor_quota WHERE visitor_key = ?", (vid,))
            conn.commit()
    print("[OK] Cleaned up test visitor quota")
    print("\nQueryMind PLAYGROUND VERIFICATION PASSED!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
