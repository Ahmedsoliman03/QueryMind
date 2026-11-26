"""Application configuration loaded from environment variables."""

import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")
os.environ.setdefault("HF_HOME", str(BASE_DIR / ".hf_cache"))


class Settings:
    """Centralized, business-agnostic settings for the Open-Source RAG Engine."""

    # Business Identity
    BUSINESS_NAME: str = os.getenv("BUSINESS_NAME", "My Business").strip() or "My Business"
    BUSINESS_CONTEXT: str = os.getenv("BUSINESS_CONTEXT", "").strip()
    DEFAULT_LANGUAGE: str = os.getenv("DEFAULT_LANGUAGE", "auto").strip().lower()

    PROJECT_NAME: str = f"{BUSINESS_NAME} RAG Assistant"
    VERSION: str = "1.0.0"

    # Pluggable Store Selection
    VECTOR_STORE: str = os.getenv("VECTOR_STORE", "qdrant").strip().lower()
    HISTORY_STORE: str = os.getenv("HISTORY_STORE", "mongodb").strip().lower()
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "gemini").strip().lower()

    # Qdrant
    QDRANT_URL: str = os.getenv("QDRANT_URL", "").strip()
    QDRANT_API_KEY: str = os.getenv("QDRANT_API_KEY", "").strip()
    QDRANT_COLLECTION: str = os.getenv("QDRANT_COLLECTION", "rag_documents").strip() or "rag_documents"

    # Chroma (Local Vector Store)
    CHROMA_PERSIST_DIR: str = os.getenv("CHROMA_PERSIST_DIR", str(BASE_DIR / "data" / "chroma")).strip()

    # MongoDB
    MONGODB_URI: str = os.getenv("MONGODB_URI", "").strip()
    MONGODB_DB: str = os.getenv("MONGODB_DB", "rag_db").strip() or "rag_db"

    # SQLAlchemy History Store (SQLite / PostgreSQL / MySQL)
    HISTORY_DB_URL: str = os.getenv("HISTORY_DB_URL", f"sqlite:///{(BASE_DIR / 'data' / 'history.db').as_posix()}").strip()

    # Live Read-Only Database Mode (Optional)
    DATABASE_URL: str = os.getenv("DATABASE_URL", "").strip()
    DB_ALLOWED_TABLES: list[str] = [
        t.strip() for t in os.getenv("DB_ALLOWED_TABLES", "").split(",") if t.strip()
    ]
    DB_MAX_ROWS: int = int(os.getenv("DB_MAX_ROWS", "50"))
    DB_TIMEOUT_SECONDS: int = int(os.getenv("DB_TIMEOUT_SECONDS", "5"))

    # LLM & Embeddings
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "").strip()
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "").strip()
    OPENAI_BASE_URL: str = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").strip()
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()

    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2").strip()
    VECTOR_SIZE: int = 384

    # Ingestion Chunking
    CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", "350"))
    CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", "40"))

    # Security, Playground & UI
    API_ACCESS_KEY: str = os.getenv("API_ACCESS_KEY", "").strip()
    ENABLE_UI: bool = os.getenv("ENABLE_UI", "true").strip().lower() in ("1", "true", "yes")
    GITHUB_REPO_URL: str = os.getenv("GITHUB_REPO_URL", "https://github.com/Ahmedsoliman03/QueryMind.git").strip()
    PLAYGROUND_MODE: bool = os.getenv("PLAYGROUND_MODE", "false").strip().lower() in ("1", "true", "yes")
    PLAYGROUND_MAX_UPLOADS: int = int(os.getenv("PLAYGROUND_MAX_UPLOADS", "1"))
    PLAYGROUND_MAX_QUESTIONS: int = int(os.getenv("PLAYGROUND_MAX_QUESTIONS", "3"))

    def validate(self) -> None:
        """Validate only the credentials required by the selected stores and LLM provider."""
        missing: list[str] = []

        if self.LLM_PROVIDER == "gemini" and not self.GEMINI_API_KEY:
            missing.append("GEMINI_API_KEY")
        elif self.LLM_PROVIDER == "openai" and not self.OPENAI_API_KEY:
            missing.append("OPENAI_API_KEY")

        if self.VECTOR_STORE == "qdrant":
            if not self.QDRANT_URL:
                missing.append("QDRANT_URL")
            if not self.QDRANT_API_KEY:
                missing.append("QDRANT_API_KEY")

        if self.HISTORY_STORE == "mongodb" and not self.MONGODB_URI:
            missing.append("MONGODB_URI")
        elif self.HISTORY_STORE in ("sql", "sqlite", "postgres", "mysql") and not self.HISTORY_DB_URL:
            missing.append("HISTORY_DB_URL")

        if missing:
            raise RuntimeError(
                f"Missing required environment variables for "
                f"(VECTOR_STORE={self.VECTOR_STORE}, HISTORY_STORE={self.HISTORY_STORE}, "
                f"LLM_PROVIDER={self.LLM_PROVIDER}): {', '.join(missing)}"
            )


settings = Settings()
