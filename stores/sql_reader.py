"""Live Read-Only Database Mode (Text-to-SQL) with strict security guardrails."""

import re
from typing import Any
from google import genai
from sqlalchemy import create_engine, inspect, text

from config import settings

FORBIDDEN_SQL_RE = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|TRUNCATE|CREATE|REPLACE|ATTACH|DETACH|PRAGMA|EXEC|EXECUTE|CALL|GRANT|REVOKE|MERGE)\b",
    re.IGNORECASE,
)


def validate_read_only_sql(sql: str, allowed_tables: list[str], max_rows: int = 50) -> str:
    """Ensure the generated SQL is a single safe SELECT statement touching only allowed tables."""
    cleaned = re.sub(r"^```(?:sql)?\s*|\s*```$", "", sql.strip(), flags=re.IGNORECASE | re.DOTALL).strip()
    cleaned = cleaned.rstrip(";").strip()

    if not cleaned:
        raise ValueError("Generated SQL query is empty.")
    if ";" in cleaned or "--" in cleaned or "/*" in cleaned:
        raise ValueError("Unsafe SQL syntax detected (multiple statements or comments are forbidden).")
    if FORBIDDEN_SQL_RE.search(cleaned):
        raise ValueError("Only read-only SELECT queries are permitted.")
    if not re.match(r"^(SELECT|WITH)\b", cleaned, re.IGNORECASE):
        raise ValueError("Query must start with SELECT or WITH.")

    if allowed_tables:
        allowed_lower = {t.lower() for t in allowed_tables}
        referenced = re.findall(r"\b(?:FROM|JOIN)\s+[\"`\[]?([a-zA-Z0-9_]+)[\"`\]]?", cleaned, re.IGNORECASE)
        for tbl in referenced:
            if tbl.lower() not in allowed_lower:
                raise ValueError(f"Access denied to table '{tbl}'. Allowed tables: {allowed_tables}")

    if not re.search(r"\bLIMIT\s+\d+\b", cleaned, re.IGNORECASE):
        cleaned = f"{cleaned} LIMIT {max_rows}"
    return cleaned


class LiveSQLReader:
    """Safe read-only SQL query executor for live operational questions."""

    def __init__(
        self,
        db_url: str | None = None,
        allowed_tables: list[str] | None = None,
        max_rows: int | None = None,
    ) -> None:
        self.db_url = (db_url if db_url is not None else settings.DATABASE_URL).strip()
        self.allowed_tables = allowed_tables if allowed_tables is not None else settings.DB_ALLOWED_TABLES
        self.max_rows = max_rows or settings.DB_MAX_ROWS
        self.engine = create_engine(self.db_url, future=True) if self.db_url else None

    @property
    def is_enabled(self) -> bool:
        return bool(self.engine and self.allowed_tables)

    def get_allowed_schema(self) -> str:
        """Return schema description ONLY for tables in DB_ALLOWED_TABLES."""
        if not self.engine:
            return ""
        inspector = inspect(self.engine)
        existing_tables = set(inspector.get_table_names())
        schema_lines: list[str] = []
        for tbl in self.allowed_tables:
            if tbl not in existing_tables:
                continue
            cols = inspector.get_columns(tbl)
            col_desc = ", ".join(f"{c['name']} ({c['type']})" for c in cols)
            schema_lines.append(f"Table `{tbl}`: {col_desc}")
        return "\n".join(schema_lines)

    def query(
        self,
        question: str,
        gemini_client: genai.Client,
        model_name: str,
        tenant_id: str | None = None,
    ) -> dict[str, Any]:
        """Translate question to safe SELECT SQL, execute it, and return rows."""
        if not self.is_enabled or not self.engine:
            raise RuntimeError("Live Database Mode is not configured.")

        schema_text = self.get_allowed_schema()
        if not schema_text:
            raise RuntimeError("None of the DB_ALLOWED_TABLES were found in the database.")

        dialect = self.engine.dialect.name
        tenant_rule = (
            f"- Filter results strictly for tenant/owner ID = '{tenant_id}' where applicable.\n"
            if tenant_id
            else ""
        )

        sql_prompt = (
            f"You are a {dialect} SQL expert.\n"
            "Write ONE read-only SELECT query to answer the user's question using ONLY the schema below.\n"
            "RULES:\n"
            "- Output ONLY the raw SQL query (no markdown, no explanation).\n"
            "- Use ONLY SELECT (never INSERT/UPDATE/DELETE/DROP).\n"
            f"- Include LIMIT {self.max_rows} or fewer.\n"
            f"{tenant_rule}\n"
            f"SCHEMA:\n{schema_text}\n\n"
            f"QUESTION: {question}\n"
            "SQL:"
        )
        resp = gemini_client.models.generate_content(model=model_name, contents=sql_prompt)
        safe_sql = validate_read_only_sql(resp.text or "", self.allowed_tables, self.max_rows)

        with self.engine.connect() as conn:
            result = conn.execute(text(safe_sql))
            columns = list(result.keys())
            rows = [dict(zip(columns, row)) for row in result.fetchmany(self.max_rows)]

        return {"sql": safe_sql, "columns": columns, "rows": rows}
