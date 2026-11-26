# GymSpot RAG Chatbot — Quickstart Guide

Run the full RAG Chatbot system in 5 simple steps:

## 1. Create & Activate Virtual Environment
```powershell
uv venv venv --python 3.11
.\venv\Scripts\Activate.ps1
```

## 2. Install Dependencies
```powershell
uv pip install -r requirements.txt
```

## 3. Configure Environment Variables
Copy `.env.example` to `.env` and fill in your credentials:
- `QDRANT_URL` & `QDRANT_API_KEY`
- `MONGODB_URI`
- `GEMINI_API_KEY`

## 4. Generate & Index the 1,000-Item Dataset
```powershell
python scripts/generate_gymspot_dataset.py
python scripts/test_phase3.py
```

## 5. Start the FastAPI Server
```powershell
uvicorn main:app --host 127.0.0.1 --port 8000
```

- **Web Dashboard:** http://127.0.0.1:8000/
- **Swagger UI:** http://127.0.0.1:8000/docs
- **Postman Collection:** `postman/RAG_System.postman_collection.json`
