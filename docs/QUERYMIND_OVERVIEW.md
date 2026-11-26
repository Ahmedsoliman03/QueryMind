# QueryMind — Complete Architecture, Business & Technology Overview

> **Product Name:** QueryMind
> **Category:** Open-Source, Business-Agnostic AI Knowledge & Live Database Assistant
> **License:** MIT
> **Repository:** https://github.com/Ahmedsoliman03/QueryMind.git

---

## 1. Vision, Business Problem & Goal

### The Problem
Businesses—whether e-commerce stores, medical clinics, SaaS apps, gyms, or enterprise portals—face three recurring hurdles when adding an AI assistant:
1. **Hallucinations:** General-purpose LLMs do not know private company policies, pricing, or live operational records, and often invent wrong answers.
2. **Vendor Lock-In:** Most RAG templates hardcode a single vector database, a single chat database, and a single business domain.
3. **Static-Only Knowledge:** Traditional RAG systems only read static PDFs and cannot answer live operational questions (e.g., *"Who is the top-rated applicant for Job #5?"* or *"Which items are in stock right now?"*).

### The Goal of QueryMind
**QueryMind** is a **plug-and-play, self-hosted AI microservice** that anyone can drop into any Web app (React, Next.js, Vue), Mobile app (Flutter, React Native, Swift, Kotlin), or Backend (Node.js, Laravel, Django) in minutes.

It is driven **100% by configuration** (`.env`)—accepting your **Business Name**, **Knowledge Sources** (PDFs and/or a Live SQL Database), and **Preferred Storage Credentials**.

---

## 2. Core Capabilities & How Each Flow Works

### A. PDF Knowledge Base Mode + Auto-Sector Discovery
1. **Upload:** You upload any PDF via `POST /api/upload-pdf/` (or the web dashboard).
2. **Parsing (`pdfplumber`):** Extracts clean text page-by-page.
3. **Chunking (`ingestion/chunker.py`):** Splits text into overlapping context windows (`CHUNK_SIZE=350`, `CHUNK_OVERLAP=40`) or preserves `[ITEM-XXXX] [Sector: ...]` tags if present.
4. **Auto-Sector Discovery (`ingestion/sector_classifier.py`):** If `sector=auto` (default), Gemini analyzes representative excerpts, automatically proposes 3–5 clean `snake_case` business sectors (e.g., `pricing_plans`, `shipping_policy`, `returns`), classifies every chunk, and returns `sectors_detected` in the API response.
5. **Embedding (`all-MiniLM-L6-v2`):** Converts each chunk into a 384-dimensional normalized vector locally at **$0 API cost**.
6. **Indexing & Retrieval:** Stores vectors + metadata in your chosen Vector Store (`Qdrant` or `LocalVectorStore`). At query time, searches top-k matching chunks filtered by `sector` (or `"all"`).

### B. Live Read-Only SQL Database Mode (`stores/sql_reader.py`)
For real-time operational questions, connect any SQL database (`DATABASE_URL`) and specify `DB_ALLOWED_TABLES`:
1. **Schema Introspection:** QueryMind reads column names/types **only** for tables listed in `DB_ALLOWED_TABLES`—sensitive tables (passwords, tokens, payments) are never exposed to the LLM.
2. **Text-to-SQL Generation:** Gemini writes a single `SELECT` query tailored to the database dialect (PostgreSQL, MySQL, SQLite).
3. **SQL Guardrail (`validate_read_only_sql`):** Before execution, strictly blocks:
   - Any non-`SELECT` statement (`INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`, `TRUNCATE`, `CREATE`, `PRAGMA`, `GRANT`, etc.)
   - Multiple statements (`;`) and SQL comments (`--`, `/*`)
   - Any table not present in `DB_ALLOWED_TABLES`
   - Automatically enforces `LIMIT` (default `50` rows) and optional `tenant_id` filtering.
4. **Grounded Synthesis:** Executes the safe `SELECT` query and synthesizes a clear, human-friendly answer from the live rows.

### C. Hybrid Auto-Router (`mode="auto"`)
When `mode="auto"` is sent to `POST /api/chat/`, QueryMind automatically decides whether the question needs **Live Database** records or **PDF Knowledge Base** documentation.

### D. Cross-Lingual Bilingual Support (Arabic & English)
Because `all-MiniLM-L6-v2` is English-optimized, QueryMind detects Arabic characters (`[\u0600-\u06FF]`) in incoming queries, translates the search query to concise English keywords via Gemini for high-accuracy vector retrieval, and instructs the LLM to reply in the user's original language (Arabic or English).

---

## 3. Complete Technology Stack (Every Tool & Why It Was Chosen)

| Package / Tool | Category | What It Does & Why It's Used |
|---|---|---|
| **Python 3.11** | Runtime | Standard ecosystem for AI, embeddings, and fast backend APIs. |
| **FastAPI** | Web Framework | High-throughput async REST API routing + automatic OpenAPI/Swagger UI at `/docs`. |
| **Uvicorn** | ASGI Server | Runs FastAPI in production and local development on port `8000`. |
| **Pydantic** | Data Validation | Strictly validates all API request/response schemas (`ChatRequest`, `UploadPDFResponse`, etc.). |
| **`python-dotenv`** | Configuration | Loads environment variables cleanly from `.env` without hardcoding secrets. |
| **`python-multipart`** | File Upload Parser | Enables FastAPI to receive `multipart/form-data` PDF uploads. |
| **`pdfplumber`** | PDF Extraction | Extracts accurate page-by-page text from uploaded PDF documents. |
| **`sentence-transformers`** | Local Embeddings | Loads HuggingFace's `all-MiniLM-L6-v2` to generate 384-dim vectors locally for free. |
| **`torch` (PyTorch)** | ML Runtime | Executes the `all-MiniLM-L6-v2` transformer model under the hood. |
| **`google-genai`** | LLM SDK | Official Google GenAI SDK calling `gemini-3.5-flash-lite` for answer synthesis, Arabic query translation, auto-sector discovery, and Text-to-SQL. |
| **`qdrant-client`** | Vector DB (Cloud) | High-performance vector similarity search with payload indexes (`sector`, `visitor_id`, `is_playground`, `indexed_at`). |
| **`numpy`** | Local Vector Math | Powers `LocalVectorStore` cosine similarity search when running with zero external accounts. |
| **`pymongo`** | Document DB (Cloud) | Stores chat sessions, Q&A message history, and PDF upload logs in MongoDB Atlas. |
| **`sqlalchemy`** | Universal SQL ORM | Powers both `SQLHistoryStore` (SQLite, PostgreSQL, MySQL, SQL Server) and `LiveSQLReader` with one unified engine. |
| **`httpx`** | HTTP Client | Used by FastAPI `TestClient` and internal HTTP verification scripts. |
| **Vanilla HTML/CSS/JS** | Frontend UI | Lightweight, zero-build bilingual (AR/EN) Landing Page (`/landing`) & Playground (`/`) with `localStorage` persistence. |
| **Docker & Compose** | Containerization | Packages QueryMind (`Dockerfile`, `docker-compose.yml`) for 1-command deployment on any VPS. |

---

## 4. Pluggable Storage Architecture (`stores/`)

QueryMind uses the **Adapter + Plugin Registry Pattern** (`stores/registry.py`):

- **Vector Store (`VECTOR_STORE`):**
  - `qdrant` → Qdrant Cloud or self-hosted Qdrant
  - `local` / `chroma` → Zero-setup local NumPy + JSON persistence (`data/chroma/local_vectors.json`)
  - *Custom:* Register any custom `VectorStore` subclass via `register_vector_store()`.
- **History Store (`HISTORY_STORE`):**
  - `mongodb` → MongoDB Atlas or self-hosted MongoDB
  - `sqlite` / `postgres` / `mysql` / `sql` → Any SQLAlchemy-compatible database via `HISTORY_DB_URL`
  - *Custom:* Register any custom `HistoryStore` subclass via `register_history_store()`.

---

## 5. Security & Production Controls

- **Zero Secrets in Repo:** `.env` and local `.db`/`.pdf` files are excluded via `.gitignore`.
- **Optional API Key Guard (`API_ACCESS_KEY`):** When set, all `/api/*` endpoints require a matching `X-API-Key` header.
- **Toggleable UI (`ENABLE_UI`):** Set `ENABLE_UI=false` to run QueryMind as a purely headless backend API.
- **24-Hour Playground Auto-Purge:** When running a public demo (`PLAYGROUND_MODE=true`), the playground can run on local storage (`VECTOR_STORE=local` + `HISTORY_STORE=sqlite`) so external Qdrant/MongoDB quotas are untouched; visitor uploads are isolated by `visitor_id` and automatically purged after 24 hours on startup and new uploads (`cleanup_expired(max_age_hours=24)`), while per-visitor quotas enforce `1 PDF` and `3 Questions`.

---

## 6. Complete API Reference

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/` | Interactive Dashboard / Playground (or API status JSON when `ENABLE_UI=false`) |
| `GET` | `/landing` | Bilingual Landing Page with `git clone` copy & interactive stack setup guide |
| `GET` | `/docs` | Auto-generated Swagger UI |
| `GET` | `/health` | Service health check |
| `GET` | `/api/config` | Returns public business name, active stores, and mode flags |
| `GET` | `/api/sectors` | Dynamically lists indexed sectors and chunk counts |
| `GET` | `/api/quota` | Returns free-trial remaining uploads & questions (when `PLAYGROUND_MODE=true`) |
| `POST` | `/api/upload-pdf/` | Upload PDF (`sector=auto` or custom sector) → parse, embed, index, log |
| `POST` | `/api/chat/` | Query with `sector`, `mode` (`pdf` / `database` / `auto`), `session_id`, `tenant_id` |
| `GET` | `/api/history/{session_id}` | Retrieve chronological persisted messages for a session |
