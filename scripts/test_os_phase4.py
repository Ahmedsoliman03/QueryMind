"""Verify Phase 4 Live Read-Only Database Mode & SQL Guardrails."""

import sqlite3
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from google import genai
from config import settings
from stores.sql_reader import LiveSQLReader, validate_read_only_sql


def main() -> int:
    print("=== Open-Source Phase 4 Live Database Mode Verification ===")

    # 1. Test SQL Guardrails
    allowed = ["jobs", "applications"]
    for bad_sql in [
        "DELETE FROM jobs WHERE id = 1",
        "DROP TABLE applications",
        "SELECT * FROM jobs; DROP TABLE jobs",
        "SELECT * FROM users_secrets",
        "UPDATE jobs SET title='x'",
    ]:
        try:
            validate_read_only_sql(bad_sql, allowed)
            raise AssertionError(f"Guardrail failed to block: {bad_sql}")
        except ValueError:
            pass
    safe = validate_read_only_sql("SELECT title FROM jobs", allowed, max_rows=25)
    assert "LIMIT 25" in safe
    print("[OK] SQL Guardrails blocked all unsafe & unauthorized queries")

    # 2. Test Live SQLite DB with hidden secret table
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "live_demo.db"
        conn = sqlite3.connect(db_path)
        conn.execute("CREATE TABLE jobs (id INTEGER PRIMARY KEY, gym_id TEXT, title TEXT)")
        conn.execute("CREATE TABLE applications (id INTEGER PRIMARY KEY, job_id INTEGER, coach_name TEXT, experience_years INTEGER, rating REAL)")
        conn.execute("CREATE TABLE users_secrets (id INTEGER PRIMARY KEY, password_hash TEXT)")
        conn.execute("INSERT INTO jobs VALUES (1, 'gym_10', 'CrossFit Coach')")
        conn.execute("INSERT INTO applications VALUES (1, 1, 'Coach Omar', 2, 4.1), (2, 1, 'Coach Sara', 7, 4.9)")
        conn.commit()
        conn.close()

        reader = LiveSQLReader(
            db_url=f"sqlite:///{db_path.as_posix()}",
            allowed_tables=["jobs", "applications"],
            max_rows=20,
        )
        schema = reader.get_allowed_schema()
        assert "users_secrets" not in schema and "jobs" in schema and "applications" in schema
        print("[OK] Schema introspection hid 'users_secrets' and exposed only allowed tables")

        client = genai.Client(api_key=settings.GEMINI_API_KEY)
        res = reader.query(
            "Who is the most experienced and highest rated coach who applied for the CrossFit Coach job?",
            gemini_client=client,
            model_name=settings.GEMINI_MODEL,
            tenant_id="gym_10",
        )
        print(f"[OK] Generated safe SQL: {res['sql']}")
        print(f"[OK] Returned rows: {res['rows']}")
        assert any("Sara" in str(r) for r in res["rows"])
        reader.engine.dispose()

    print("\nOPEN-SOURCE PHASE 4 VERIFICATION PASSED!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
