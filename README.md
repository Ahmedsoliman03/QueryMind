# QueryMind

A **business-agnostic, pluggable Retrieval-Augmented Generation (RAG) microservice** built with FastAPI. Configure your **Business Name**, **API Credentials**, and **Knowledge Source** (PDFs with Auto-Sector Discovery and/or a Live Read-Only SQL Database) in minutes.

---

## Key Features

- **Business-Agnostic:** Driven entirely by `.env` (`BUSINESS_NAME`, `BUSINESS_CONTEXT`, `DEFAULT_LANGUAGE`).
- **PDF Mode + Auto-Sector Discovery:** Upload any raw PDF (`sector=auto`) and AI automatically discovers 3-5 business sectors and indexes chunks for fast filtered retrieval.
- **Live Read-Only SQL Mode:** Connect PostgreSQL, MySQL, or SQLite with `DB_ALLOWED_TABLES` allowlisting, `SELECT`-only SQL guardrails, automatic row limits, and optional `tenant_id` filtering.
- **Pluggable Storage Adapters:**
  - **Vector Store:** `local` (zero external accounts) or `qdrant`
  - **History Store:** `sqlite` (zero external accounts), `mongodb`, `postgresql`, or `mysql`
  - **Extensible Registry:** Register custom adapters via `stores/registry.py`.
- **Interactive Landing Page (`/landing`) & Dashboard (`/`):** Includes one-click `git clone` copy, interactive stack setup guide, and toggleable UI (`ENABLE_UI=true/false`).

---

## Quickstart (Docker — Recommended for VPS/Servers)

```bash
cp .env.example .env
# Edit .env with your BUSINESS_NAME, GEMINI_API_KEY, and preferred stores
docker compose up -d
```

- **Landing & Setup Guide:** `http://localhost:8000/landing`
- **Web Dashboard:** `http://localhost:8000/`
- **Swagger API Docs:** `http://localhost:8000/docs`

## Quickstart (Local Python)

```bash
uv venv venv --python 3.11
uv pip install --python venv/Scripts/python.exe -r requirements.txt
cp .env.example .env
uvicorn main:app --host 0.0.0.0 --port 8000
```

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/config` | Public business & stack configuration |
| `GET` | `/api/sectors` | Dynamically list indexed sectors & counts |
| `POST` | `/api/upload-pdf/` | Upload PDF (`sector=auto` or custom sector) |
| `POST` | `/api/chat/` | Chat (`mode`: `pdf`, `database`, or `auto`) |
| `GET` | `/api/history/{session_id}` | Retrieve persisted session messages |
| `GET` | `/health` | Service health check |

> Set `API_ACCESS_KEY` in `.env` to require `X-API-Key` header on all `/api/*` endpoints.

---

## License

MIT License — see [LICENSE](LICENSE).
