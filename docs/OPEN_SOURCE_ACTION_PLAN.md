# Open-Source RAG Engine — Action Plan & Checklist

> **Goal:** Build a **100% Business-Agnostic, Pluggable Open-Source RAG Microservice** that accepts:
> 1. **Business Identity** (`BUSINESS_NAME`, `BUSINESS_CONTEXT`)
> 2. **Knowledge Source** (Any PDF with **Auto-Sector Discovery**, AND/OR a **Live Read-Only SQL Database**)
> 3. **Pluggable Storage & Credentials** (Choose Cloud `Qdrant`/`MongoDB`/`Postgres` OR Zero-Setup Local `Chroma`/`SQLite`)

---

## 🗺️ Phase Overview

```
Phase 1 → Generalize Configuration (✅ Complete)
Phase 2 → Dynamic Sectors, Auto-Sector Discovery & Config API
Phase 3 → Pluggable Storage Adapters (Qdrant/Chroma + MongoDB/SQLite)
Phase 4 → Live Read-Only Database Mode (Text-to-SQL + Security Guardrails)
Phase 5 → Generic Frontend Dashboard (Dynamic Branding & Headless Toggle)
Phase 6 → Dockerization & VPS Production Setup (Track A)
Phase 7 → TypeScript NPM Package (Track B — Optional Zero-Python SDK/Gateway)
Phase 8 → Open-Source Documentation, Licensing & Public Release
```

---

## ✅ Phase 1 — Generalize Configuration (Business-Agnostic Core)

- [x] **1.1** Update `config.py` and `.env.example` (`BUSINESS_NAME`, `BUSINESS_CONTEXT`, `DEFAULT_LANGUAGE`, `QDRANT_COLLECTION`)
- [x] **1.2** Refactor `rag/engine.py` to remove hardcoded business names and use dynamic settings
- [x] **1.3** Refactor `main.py` FastAPI metadata (`title`, `description`)
- [x] **1.4** Add startup credential validation (`settings.validate()`)

---

## 🔲 Phase 2 — Dynamic Sectors, Auto-Sector Discovery & Config API

> **Goal:** Let users upload any raw PDF without manually tagging it — AI discovers & assigns business sectors automatically and returns them in the API response.

### Tasks

- [x] **2.1** Update `ingestion/chunker.py` to support generic `[ITEM-XXXX] [Sector: ...]` tags AND arbitrary unformatted PDFs with configurable `CHUNK_SIZE` / `CHUNK_OVERLAP`
- [x] **2.2** Create `ingestion/sector_classifier.py` (**Auto-Sector Discovery**):
  - When `sector` is `"auto"` or omitted on upload, use Gemini to cluster/classify chunks into 3–5 clear business sectors
  - Return `sectors_detected` list in `POST /api/upload-pdf/` response
- [x] **2.3** Create `api/config_routes.py`:
  - `GET /api/config` → returns `business_name`, `business_context`, `vector_store`, `history_store`, `db_mode_enabled`
  - `GET /api/sectors` → dynamically returns all indexed sectors and document counts
- [x] **2.4** Update `POST /api/chat/` so `sector` defaults to `"all"`
- [x] **2.5** Add optional `API_ACCESS_KEY` header protection for self-hosted production deployments

---

## 🔲 Phase 3 — Pluggable Storage Adapters (Vector & History Stores)

> **Goal:** Allow users to choose their preferred databases in `.env` (`VECTOR_STORE` and `HISTORY_STORE`) without changing code.

### Tasks

- [x] **3.1** Create `stores/vector_base.py` (abstract interface: `ensure_collection`, `upsert`, `search`, `list_sectors`, `count`)
- [x] **3.2** Create `stores/qdrant_store.py` (adapts existing Qdrant Cloud client to `VectorStore`)
- [x] **3.3** Create `stores/chroma_store.py` (local persistent vector DB using `chromadb` — zero external account needed!)
- [x] **3.4** Create `stores/history_base.py` (abstract interface: `create_session`, `save_message`, `get_history`, `log_upload`)
- [x] **3.5** Create `stores/mongo_store.py` (adapts existing MongoDB Atlas client to `HistoryStore`)
- [x] **3.6** Create `stores/sqlite_store.py` (local file-based SQLite history store — zero external account needed!)
- [x] **3.7** Update `config.py` `settings.validate()` to validate **only** the credentials required by the selected `VECTOR_STORE` and `HISTORY_STORE`
- [x] **3.8** Wire `RAGEngine` and API endpoints to use the configured adapters via factory functions

---

## 🔲 Phase 4 — Live Read-Only Database Mode (Text-to-SQL)

> **Goal:** Give the service a second optional mode to answer live operational questions from the user's SQL database with strict built-in security guardrails.

### Tasks

- [x] **4.1** Add `.env` config: `DATABASE_URL` (optional), `DB_ALLOWED_TABLES` (comma-separated allowlist), `DB_MAX_ROWS=50`, `DB_TIMEOUT_SECONDS=5`
- [x] **4.2** Create `stores/sql_reader.py`:
  - Introspect schema **only** for tables listed in `DB_ALLOWED_TABLES`
  - **SQL Guardrail:** strictly allow single `SELECT` statements only (block `INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`, `;`, comments)
  - Enforce automatic `LIMIT` and query timeout
- [x] **4.3** Add `mode` parameter to `POST /api/chat/` (`"pdf"`, `"database"`, or `"auto"` router) + optional `tenant_id` filter
- [x] **4.4** Test Live Database Mode with sample SQLite/PostgreSQL data and verify guardrails block unsafe queries

---

## 🔲 Phase 5 — Interactive Landing Page & Generic Dashboard

> **Goal:** Provide a clean Landing Page explaining the service + interactive tech-stack setup instructions + copyable `git clone` button, plus an optional toggleable chat/upload dashboard (`ENABLE_UI=true/false`).

### Tasks

- [x] **5.1** Create an interactive **Landing Page** (`/landing` or root `/` when configured) featuring:
  - Clear explanation of the RAG Microservice, PDF Mode, Live Database Mode, and Pluggable Stores
  - One-click **Copy `git clone` Command** button (no need to navigate GitHub manually)
  - **Interactive Technology Selector** (Vector DB, History DB, LLM, Data Mode) that dynamically generates tailored step-by-step setup instructions and `.env` config from scratch
- [x] **5.2** Update `static/index.html` & `static/app.js` (Dashboard `/app` or `/`) to fetch `/api/config` and `/api/sectors` on load
- [x] **5.3** Support `Auto-Discover Sectors` option + custom sector input on the PDF upload form
- [x] **5.4** Add Mode switcher (`PDF Knowledge Base` / `Live Database` / `Auto`) when `db_mode_enabled` is true
- [x] **5.5** Add `ENABLE_UI` toggle in `main.py` for headless API-only deployments

---

## ✅ Phase 6 — Dockerization & VPS Setup (Track A)

> **Goal:** Package the Python Microservice so any team can deploy it on their own VPS/server alongside their main project in 60 seconds.

### Tasks

- [x] **6.1** Create `Dockerfile` (Python 3.11-slim, non-root user, pre-installed dependencies)
- [x] **6.2** Create `.dockerignore`
- [x] **6.3** Create `docker-compose.yml` with `env_file`, persistent volumes (`hf_cache`, `local_data`), and `/health` check
- [ ] **6.4** Test `docker compose up --build` locally
- [ ] **6.5** Add Nginx reverse-proxy example config for production VPS

---

## 🔲 Phase 7 — TypeScript NPM Package (Track B — Optional)

> **Goal:** Provide a lightweight JS/TS SDK (or standalone Node gateway) on NPM for Next.js/Node developers.

### Tasks

- [ ] **7.1** Initialize TypeScript package (`package.json`, `tsconfig.json`, `tsup`)
- [ ] **7.2** Implement `createRagClient` / `createRagGateway` accepting `{ businessName, credentials }`
- [ ] **7.3** Add unit tests and publish to NPM

---

## 🔲 Phase 8 — Open-Source Docs, Licensing & Public Release

> **Goal:** Prepare the repository for public GitHub release.

### Tasks

- [x] **8.1** Add `LICENSE` (MIT)
- [x] **8.2** Write comprehensive `README.md` (Architecture, Pluggable Stores table, Auto-Sectors, Read-Only DB Security Guide, Web/Mobile integration examples)
- [ ] **8.3** Move GymSpot-specific files into `examples/gymspot/` as a reference demo
- [x] **8.4** Audit `.gitignore` & repo to ensure zero secrets/credentials are tracked
- [ ] **8.5** Tag `v1.0.0` release on GitHub

---

## 📊 Phase Completion Tracker

| Phase | Description | Status |
|---|---|---|
| Phase 1 | Generalize Configuration | ✅ Complete |
| Phase 2 | Dynamic Sectors & Auto-Sector Discovery | ✅ Complete |
| Phase 3 | Pluggable Storage Adapters | ✅ Complete |
| Phase 4 | Live Read-Only Database Mode | ✅ Complete |
| Phase 5 | Interactive Landing Page & Generic UI | ✅ Complete |
| Phase 6 | Dockerization & VPS Setup | 🔄 Files Ready (Docker build pending local Docker) |
| Phase 7 | TypeScript NPM Package (Optional) | 🔲 Optional Track B |
| Phase 8 | Open-Source Docs & Release | 🔄 Core Docs Ready (`LICENSE`, `README.md`) |
