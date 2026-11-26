# RAG Chatbot System — Action Plan

> **Methodology:** Phase-by-phase incremental build
> **Tracking:** Check off each task as completed ✅

---

## 🗺️ Phase Overview

```
Phase 1 → Environment Setup
Phase 2 → Dataset Generation & PDF Parsing
Phase 3 → Embeddings + Qdrant Indexing
Phase 4 → MongoDB Integration
Phase 5 → RAG Engine (Core Logic)
Phase 6 → FastAPI Endpoints
Phase 7 → Frontend UI
Phase 8 → Testing, Postman & Documentation
```

---

## ✅ Phase 1 — Environment Setup

> **Goal:** A clean, reproducible Python environment with all dependencies installed and all API keys configured.

### Tasks

- [x] **1.1** Confirm Python 3.11+ is installed (`python --version`)
- [x] **1.2** Create and activate a virtual environment (`venv`)
- [x] **1.3** Create `requirements.txt` with all project dependencies
- [x] **1.4** Install all packages via `pip install -r requirements.txt`
- [x] **1.5** Create `.env.example` template file
- [x] **1.6** Create `.env` file and populate with real API keys:
  - [x] `QDRANT_URL`
  - [x] `QDRANT_API_KEY`
  - [x] `MONGODB_URI`
  - [x] `GEMINI_API_KEY`
- [x] **1.7** Create `.gitignore` (exclude `.env`, `__pycache__`, `venv/`, `data/`)
- [x] **1.8** Create `config.py` to load all env variables via `python-dotenv`
- [x] **1.9** Create full project folder structure (all directories + `__init__.py` files)
- [x] **1.10** Verify all API connections work (run a quick ping/test script)

### Deliverables
- Working virtual environment
- All packages installed
- `.env` configured and tested
- Project skeleton created

---

## ✅ Phase 2 — Dataset Generation & PDF Parsing

> **Goal:** Produce a 1,000-item sector-specific PDF and a parser that extracts clean, chunked text.

### Tasks

#### 2A — Dataset Generation
- [x] **2.1** Decide on the sector/domain for the dataset
  - Option A: Scan an **existing local project** (see Project Scanning section below)
  - Option B: Auto-generate a synthetic dataset (E-Commerce / Healthcare / Finance)
- [x] **2.2** Generate or export the dataset as a structured PDF file
- [x] **2.3** Place the PDF in the `data/` directory

#### 2B — PDF Parser Module
- [x] **2.4** Create `ingestion/pdf_parser.py`
  - Function: `extract_text_from_pdf(file_path) → list[dict]`
  - Each dict contains: `{ page_num, raw_text, source_file }`
- [x] **2.5** Create `ingestion/chunker.py`
  - Function: `chunk_text(text, chunk_size=500, overlap=50) → list[str]`
  - Sliding window approach with token overlap
- [x] **2.6** Write a test script to parse the PDF and print chunk samples
- [x] **2.7** Verify chunk quality (no truncated sentences, proper size distribution)

### Deliverables
- `data/dataset.pdf` with 1,000 items
- Working `pdf_parser.py` and `chunker.py`
- Verified chunk output printed to console

---

## ✅ Phase 3 — Embeddings + Qdrant Indexing

> **Goal:** Convert all text chunks into 384-dimensional vectors and store them in Qdrant.

### Tasks

#### 3A — Embedding Module
- [x] **3.1** Create `embeddings/embedder.py`
  - Load `all-MiniLM-L6-v2` model on startup (cached after first download)
  - Function: `generate_embedding(text: str) → list[float]`
  - Function: `generate_batch_embeddings(texts: list[str]) → list[list[float]]`
- [x] **3.2** Test embedding generation on a sample sentence
- [x] **3.3** Confirm output vector dimension is 384

#### 3B — Qdrant Client Module
- [x] **3.4** Create `database/qdrant_client.py`
  - Connect to Qdrant Cloud using URL + API Key from `.env`
  - Function: `create_collection(name, vector_size=384)`
  - Function: `upsert_vectors(collection, vectors, payloads)`
  - Function: `search_vectors(collection, query_vector, sector_filter, top_k=5)`
- [x] **3.5** Create the Qdrant collection: `rag_documents`

#### 3C — Ingestion Pipeline
- [x] **3.6** Create `ingestion/ingest_pipeline.py`
  - Orchestrate: Parse PDF → Chunk → Embed → Upsert to Qdrant
  - Each upserted point has payload: `{ item_id, content, sector, source_file, chunk_index }`
- [x] **3.7** Run full ingestion on the 1,000-item dataset
- [x] **3.8** Verify in Qdrant dashboard that all vectors are stored
- [x] **3.9** Run a manual test similarity search query

### Deliverables
- `embeddings/embedder.py` working
- `database/qdrant_client.py` connected
- 1,000 vectors indexed in Qdrant with metadata

---

## ✅ Phase 4 — MongoDB Integration

> **Goal:** Set up MongoDB for chat session management and document upload logging.

### Tasks

- [x] **4.1** Create `database/mongo_client.py`
  - Connect to MongoDB Atlas using URI from `.env`
  - Database: `rag_db`
- [x] **4.2** Define and create collections:
  - `sessions` — stores chat session metadata
  - `messages` — stores individual Q&A pairs per session
  - `upload_logs` — records each PDF upload event
- [x] **4.3** Implement CRUD functions:
  - `create_session(sector) → session_id`
  - `save_message(session_id, role, content, sources)`
  - `get_session_history(session_id) → list[dict]`
  - `log_upload(filename, sector, chunk_count)`
- [x] **4.4** Test all MongoDB functions with mock data
- [x] **4.5** Verify data appears in MongoDB Atlas UI

### Deliverables
- `database/mongo_client.py` with full CRUD
- 3 collections created in MongoDB Atlas
- All functions tested

---

## ✅ Phase 5 — RAG Engine (Core Logic)

> **Goal:** Build the brain of the system — the pipeline that turns a user query into a grounded, cited answer.

### Tasks

- [x] **5.1** Create `rag/engine.py`
- [x] **5.2** Implement `RAGEngine` class with:
  - `__init__`: Load embedder, Qdrant client, Mongo client, Gemini client
  - `retrieve(query, sector, top_k=5) → list[dict]` — vector search
  - `build_prompt(query, retrieved_chunks) → str` — assemble context prompt
  - `generate_answer(prompt) → str` — call Gemini 2.5 API
  - `answer(query, sector, session_id) → dict` — full pipeline
- [x] **5.3** Design the Gemini prompt template:
  - System instruction: "Answer ONLY based on the context below. If not found, say so."
  - Include retrieved chunks with source labels
  - Ask for structured output with citations
- [x] **5.4** Test the full RAG pipeline end-to-end (console only)
- [x] **5.5** Verify answers include source chunk references
- [x] **5.6** Test edge case: query that has no relevant results

### Deliverables
- `rag/engine.py` fully functional
- End-to-end console test passing
- Answers with citations verified

---

## ✅ Phase 6 — FastAPI Endpoints

> **Goal:** Expose all system functionality through a clean, documented REST API.

### Tasks

- [x] **6.1** Create `main.py` — FastAPI app initialization
  - Mount `/static` for frontend files
  - Include routers from `api/`
  - Add CORS middleware
  - Add startup event (initialize RAG engine)
- [x] **6.2** Create `api/upload.py`
  - `POST /api/upload-pdf/`
  - Accept: `file (UploadFile)`, `sector (str)`
  - Process: Save temp file → Parse → Chunk → Embed → Upsert
  - Return: `{ success, chunks_indexed, sector, filename }`
- [x] **6.3** Create `api/chat.py`
  - `POST /api/chat/`
  - Accept: `{ session_id, sector, query }`
  - Process: RAG pipeline → Save to MongoDB
  - Return: `{ answer, sources: [{content, source_file, chunk_index}], session_id }`
- [x] **6.4** Create `api/history.py`
  - `GET /api/history/{session_id}`
  - Return: full message list for the session
- [x] **6.5** Add request/response Pydantic models for all endpoints
- [x] **6.6** Test all endpoints via Swagger UI at `/docs`
- [x] **6.7** Add proper HTTP error handling (400, 404, 500 with descriptive messages)

### Deliverables
- FastAPI app running on `http://localhost:8000`
- All 4 endpoints functional
- Swagger UI accessible at `/docs`

---

## ✅ Phase 7 — Frontend UI

> **Goal:** A polished, responsive single-page application for end users.

### Tasks

- [x] **7.1** Create `static/index.html` — SPA structure
  - Navigation header with project title
  - Two-panel layout: Upload panel + Chat panel
- [x] **7.2** Create `static/style.css` — responsive styling
  - Dark/light theme support
  - Mobile-friendly layout
  - Chat bubble styling (user vs. assistant)
  - Source citation card styling
- [x] **7.3** Create `static/app.js` — frontend logic
  - Sector selector dropdown
  - File upload widget with progress indicator
  - Chat input + send button
  - `fetch()` calls to `/api/upload-pdf/` and `/api/chat/`
  - Render message history from API responses
  - Display source citations below each answer
  - Session ID persistence via `localStorage`
- [x] **7.4** Test UI in Chrome, Firefox, and mobile viewport
- [x] **7.5** Verify upload flow works end-to-end through UI
- [x] **7.6** Verify chat flow shows answers + sources correctly

### Deliverables
- Fully functional SPA at `http://localhost:8000/`
- Upload + Chat features working via UI
- Source citations displayed properly

---

## ✅ Phase 8 — Testing, Postman & Documentation

> **Goal:** Ensure production-readiness with thorough testing and complete documentation.

### Tasks

#### 8A — Postman Collection
- [x] **8.1** Create `postman/RAG_System.postman_collection.json`
- [x] **8.2** Add request: `Upload PDF` (POST /api/upload-pdf/)
  - Pre-configured with form-data body
  - Example response saved
- [x] **8.3** Add request: `Chat Query` (POST /api/chat/)
  - Pre-configured JSON body with example query
  - Example response with sources saved
- [x] **8.4** Add request: `Get Chat History` (GET /api/history/{session_id})
- [x] **8.5** Add environment variables: `base_url`, `session_id`
- [x] **8.6** Export and verify the collection can be imported into Postman

#### 8B — End-to-End Testing
- [x] **8.7** Full flow test: Upload PDF → Index → Chat → Verify sources
- [x] **8.8** Test sector filtering (upload to sector A, query sector B → no results)
- [x] **8.9** Test session history retrieval
- [x] **8.10** Load test: 10 concurrent chat requests
- [x] **8.11** Verify Qdrant dashboard shows correct vector counts
- [x] **8.12** Verify MongoDB shows all sessions and messages

#### 8C — Final Documentation
- [x] **8.13** Verify Swagger UI `/docs` has accurate descriptions for all endpoints
- [x] **8.14** Update `PROJECT_OVERVIEW.md` with any changes made during build
- [x] **8.15** Write a `QUICKSTART.md` — 5-step guide for running the project fresh

### Deliverables
- Postman collection exported as `.json`
- All tests passing
- Swagger UI fully populated
- Documentation complete

---

## 📊 Phase Completion Tracker

| Phase | Description | Status |
|---|---|---|
| Phase 1 | Environment Setup | ✅ Complete |
| Phase 2 | Dataset Generation & PDF Parsing | ✅ Complete |
| Phase 3 | Embeddings + Qdrant Indexing | ✅ Complete |
| Phase 4 | MongoDB Integration | ✅ Complete |
| Phase 5 | RAG Engine | ✅ Complete |
| Phase 6 | FastAPI Endpoints | ✅ Complete |
| Phase 7 | Frontend UI | ✅ Complete |
| Phase 8 | Testing & Documentation | ✅ Complete |

> Update status to: 🔲 Not Started → 🔄 In Progress → ✅ Complete

---

## 🏗️ Project Scanning Mode (For Existing Projects)

> Use this approach when the dataset should be **extracted from an existing codebase or business project** rather than a synthetic dataset.

### How It Works

```
Your Local Project Folder
        │
        ▼
AI Scanner reads all relevant files:
  • Source code files (.py, .js, .ts, .java, etc.)
  • README and documentation (.md, .txt, .rst)
  • Config files (.json, .yaml, .toml)
  • Comments, docstrings, function signatures
        │
        ▼
Business Intelligence Extracted:
  • Features & modules
  • API endpoints
  • Data models
  • Dependencies & integrations
  • Business logic descriptions
        │
        ▼
Structured 1,000-item dataset generated
        │
        ▼
Exported as PDF → fed into RAG pipeline
```

### What Gets Extracted

| Category | Examples |
|---|---|
| **Features** | "User authentication module supports OAuth2 and JWT tokens" |
| **API Endpoints** | "POST /api/orders creates a new order with line items and payment" |
| **Data Models** | "Product entity has: id, name, price, category, stock_count" |
| **Business Rules** | "Discount applies only when cart total exceeds $50" |
| **Integrations** | "System integrates with Stripe for payments and SendGrid for email" |
| **Dependencies** | "Uses Redis for caching with 15-minute TTL on product queries" |

### Steps to Enable Project Scanning

1. **Provide the path** to your local project folder
2. The scanner reads all code and documentation files
3. AI extracts structured business information
4. 1,000 items are formatted and exported to PDF
5. PDF is placed in `data/` and ingested normally

> ✅ **This is the recommended approach** when you have a real project — the RAG system becomes a **live knowledge base** of your own codebase!
