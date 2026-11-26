# RAG Chatbot System — Project Overview

> **Version:** 1.0.0
> **Language:** Python
> **Last Updated:** November 2026

---

## 📌 What Is This System?

This project is a **Retrieval-Augmented Generation (RAG) Chatbot** — an AI-powered question-answering system that:

1. **Ingests** large-scale sector-specific documents (PDFs containing 1,000+ structured items)
2. **Vectorizes** document content using state-of-the-art sentence embeddings
3. **Stores** embeddings in a high-performance vector database for fast semantic search
4. **Serves** natural-language queries through a REST API backed by a generative AI model
5. **Presents** an interactive web dashboard for end users

Unlike a generic chatbot (e.g., ChatGPT), this system **only answers from your own documents**, making it ideal for domain-specific, private-knowledge use cases.

---

## 🧠 Core Concept — How RAG Works

```
User Question
      │
      ▼
[Embedding Model] ──► Convert question to a vector
      │
      ▼
[Qdrant Vector DB] ──► Find top-5 most relevant document chunks
      │
      ▼
[Context Assembly] ──► Combine retrieved chunks into a prompt
      │
      ▼
[Gemini 2.5 LLM] ──► Generate a grounded, cited answer
      │
      ▼
Final Answer + Sources ──► Returned to user via API / UI
```

**Key benefit:** The AI never "hallucinates" beyond your documents — every answer is traceable to a source chunk.

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                      CLIENT LAYER                       │
│          Vanilla HTML / CSS / JavaScript SPA            │
│    (File Upload Widget + Real-time Chat Interface)      │
└───────────────────────┬─────────────────────────────────┘
                        │ HTTP / REST
┌───────────────────────▼─────────────────────────────────┐
│                      API LAYER                          │
│                   FastAPI (Python)                      │
│   POST /api/upload-pdf/   POST /api/chat/   GET /       │
│        GET /api/history/{session_id}                    │
└──────────┬─────────────────────────┬────────────────────┘
           │                         │
┌──────────▼──────────┐   ┌──────────▼──────────────────┐
│   VECTOR LAYER      │   │     METADATA / LOG LAYER    │
│   Qdrant Cloud      │   │      MongoDB Atlas          │
│                     │   │                             │
│ • Dense embeddings  │   │ • Chat session history      │
│ • Payload metadata  │   │ • User queries & responses  │
│ • Sector filtering  │   │ • Document upload logs      │
│ • ANN similarity    │   │ • Sector configurations     │
└──────────▲──────────┘   └─────────────────────────────┘
           │
┌──────────┴──────────────────────────────────────────────┐
│                   INGESTION LAYER                       │
│                                                         │
│  PDF Parsing → Text Chunking → Embedding Generation     │
│  (PyMuPDF / pdfplumber → Sentence Transformers)         │
└─────────────────────────────────────────────────────────┘
```

---

## 🛠️ Technical Stack

| Component | Technology | Purpose |
|---|---|---|
| **Language** | Python 3.11+ | Core runtime |
| **API Framework** | FastAPI | Async REST endpoints + Swagger |
| **LLM** | Google Gemini 2.5 | Answer generation |
| **Embeddings** | HuggingFace `all-MiniLM-L6-v2` | Text → Vector conversion |
| **Vector DB** | Qdrant Cloud | Semantic similarity search |
| **Document DB** | MongoDB Atlas | Sessions, logs, metadata |
| **PDF Parsing** | pdfplumber + PyMuPDF | Extract & chunk text |
| **Frontend** | HTML5 / CSS3 / Vanilla JS | Interactive chat UI |
| **Testing** | Postman Collection + Swagger UI | API documentation & QA |
| **Config** | python-dotenv | Secure environment variables |

---

## 📂 Project Structure

```
rag-system/
│
├── docs/                          ← You are here
│   ├── PROJECT_OVERVIEW.md        ← This file
│   └── ACTION_PLAN.md             ← Phase-by-phase build plan
│
├── data/                          ← Raw PDF files go here
│   └── *.pdf
│
├── ingestion/                     ← PDF parsing & chunking module
│   ├── __init__.py
│   ├── pdf_parser.py              ← Extract text from PDFs
│   └── chunker.py                 ← Split text into context windows
│
├── embeddings/                    ← Embedding generation module
│   ├── __init__.py
│   └── embedder.py                ← HuggingFace sentence-transformers
│
├── database/                      ← Database clients
│   ├── __init__.py
│   ├── qdrant_client.py           ← Vector upsert & search
│   └── mongo_client.py            ← Session & log management
│
├── rag/                           ← Core RAG engine
│   ├── __init__.py
│   └── engine.py                  ← Query → Retrieve → Generate
│
├── api/                           ← FastAPI route handlers
│   ├── __init__.py
│   ├── upload.py                  ← /api/upload-pdf/ endpoint
│   └── chat.py                    ← /api/chat/ endpoint
│
├── static/                        ← Frontend UI
│   ├── index.html
│   ├── style.css
│   └── app.js
│
├── postman/                       ← API testing
│   └── RAG_System.postman_collection.json
│
├── main.py                        ← FastAPI app entry point
├── config.py                      ← Settings & env vars loader
├── requirements.txt               ← All Python dependencies
├── .env                           ← API keys (never commit this!)
├── .env.example                   ← Template for .env
└── .gitignore                     ← Excludes .env, __pycache__, etc.
```

---

## 🔑 Required API Keys

Before running the system, you need the following credentials:

| Service | Where to Get It | Free Tier |
|---|---|---|
| **Qdrant** API Key + URL | [cloud.qdrant.io](https://cloud.qdrant.io) | ✅ Yes |
| **MongoDB** Connection String | [mongodb.com/atlas](https://www.mongodb.com/atlas) | ✅ Yes |
| **Google Gemini** API Key | [aistudio.google.com](https://aistudio.google.com) | ✅ Yes |

---

## 🌐 API Endpoints Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Serves the interactive web UI |
| `GET` | `/docs` | Swagger UI (auto-generated) |
| `POST` | `/api/upload-pdf/` | Upload, parse, embed & index a PDF |
| `POST` | `/api/chat/` | Submit a query and receive a cited answer |
| `GET` | `/api/history/{session_id}` | Retrieve session chat history |

---

## 📊 Data Flow — Upload Pipeline

```
1. User uploads PDF via UI
        │
2. FastAPI receives multipart/form-data
        │
3. pdfplumber extracts raw text page-by-page
        │
4. Chunker splits text into ~500-token windows with 50-token overlap
        │
5. HuggingFace model generates 384-dim embedding per chunk
        │
6. Each (vector, metadata) pair upserted into Qdrant
        │
7. Upload log saved to MongoDB
        │
8. Success response returned to UI
```

## 💬 Data Flow — Chat Pipeline

```
1. User types a question + selects sector
        │
2. FastAPI /api/chat/ receives request
        │
3. Question embedded into 384-dim vector
        │
4. Qdrant similarity search (top-5 chunks, filtered by sector)
        │
5. Retrieved chunks assembled into Gemini prompt
        │
6. Gemini 2.5 generates grounded answer
        │
7. Response + sources saved to MongoDB (session log)
        │
8. Answer + source citations returned to UI
```

---

## ✅ Success Criteria

- [ ] System successfully indexes 1,000-item PDF dataset
- [ ] Query response time < 3 seconds end-to-end
- [ ] Chat answers always include source attribution
- [ ] UI accessible from any modern browser
- [ ] All endpoints documented in Postman + Swagger
- [ ] Session history persisted across page reloads
