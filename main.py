"""FastAPI application entry point for the GymSpot RAG Chatbot System."""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

from api.auth import verify_api_key
from api.chat import router as chat_router
from api.config_routes import router as config_router
from api.history import router as history_router
from api.upload import router as upload_router
from config import settings
from embeddings.embedder import get_embedder_model
from rag.engine import RAGEngine
from stores.registry import get_history_store, get_vector_store

STATIC_DIR = Path(__file__).resolve().parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Validate credentials, clean up expired playground vectors, and initialize RAG."""
    settings.validate()
    get_history_store().ensure_indexes()
    if settings.PLAYGROUND_MODE:
        try:
            get_vector_store().cleanup_expired(max_age_hours=24)
        except Exception:
            pass
    get_embedder_model()
    app.state.rag_engine = RAGEngine()
    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description=(
        f"Open-Source Retrieval-Augmented Generation (RAG) REST API for {settings.BUSINESS_NAME} "
        "powered by HuggingFace all-MiniLM-L6-v2, Qdrant, MongoDB, and Gemini."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

api_deps = [Depends(verify_api_key)]
app.include_router(config_router, dependencies=api_deps)
app.include_router(upload_router, dependencies=api_deps)
app.include_router(chat_router, dependencies=api_deps)
app.include_router(history_router, dependencies=api_deps)


@app.get("/health", tags=["System"], summary="Health check")
async def health_check() -> dict[str, str]:
    """Return service health status."""
    return {"status": "ok", "service": settings.PROJECT_NAME, "version": settings.VERSION}


@app.get("/", tags=["Frontend"], summary="Serve the interactive web dashboard", response_model=None)
async def serve_frontend():
    """Serve static/index.html when ENABLE_UI is true, otherwise return API status."""
    if not settings.ENABLE_UI:
        return {"status": "ok", "service": settings.PROJECT_NAME, "docs": "/docs", "landing": "/landing"}
    index_file = STATIC_DIR / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    return HTMLResponse("<h1>RAG API is running</h1><p>Visit <a href='/docs'>/docs</a> for Swagger UI.</p>")


@app.get("/landing", tags=["Frontend"], summary="Serve the Open-Source interactive landing page", response_model=None)
async def serve_landing():
    """Serve static/landing.html with clone command and tech-stack setup guide."""
    landing_file = STATIC_DIR / "landing.html"
    if landing_file.exists():
        return FileResponse(landing_file)
    return HTMLResponse("<h1>Landing page not found</h1>")
