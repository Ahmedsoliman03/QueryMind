"""Configuration and dynamic sector discovery endpoints."""

from fastapi import APIRouter, Request

from api.quota import get_quota_status, resolve_visitor_id
from config import settings
from stores.registry import get_vector_store

router = APIRouter(prefix="/api", tags=["System"])


@router.get("/config", summary="Get public business & stack configuration")
async def get_public_config() -> dict:
    """Return non-sensitive runtime configuration for UI and client SDKs."""
    return {
        "business_name": settings.BUSINESS_NAME,
        "business_context": settings.BUSINESS_CONTEXT,
        "default_language": settings.DEFAULT_LANGUAGE,
        "vector_store": settings.VECTOR_STORE,
        "history_store": settings.HISTORY_STORE,
        "llm_provider": settings.LLM_PROVIDER,
        "db_mode_enabled": bool(settings.DATABASE_URL and settings.DB_ALLOWED_TABLES),
        "enable_ui": settings.ENABLE_UI,
        "github_repo_url": settings.GITHUB_REPO_URL,
        "api_key_required": bool(settings.API_ACCESS_KEY),
        "playground_mode": settings.PLAYGROUND_MODE,
        "max_uploads": settings.PLAYGROUND_MAX_UPLOADS,
        "max_questions": settings.PLAYGROUND_MAX_QUESTIONS,
    }


@router.get("/quota", summary="Get visitor free-trial quota status")
async def get_quota(request: Request) -> dict:
    """Return remaining PDF uploads and questions for the current visitor."""
    visitor_id = resolve_visitor_id(request)
    return get_quota_status(visitor_id)


@router.get("/sectors", summary="List all indexed business sectors dynamically")
async def get_sectors(request: Request) -> dict:
    """Query the active vector store for all indexed sectors and chunk counts."""
    visitor_id = resolve_visitor_id(request) if settings.PLAYGROUND_MODE else None
    sectors = get_vector_store().list_sectors(visitor_id=visitor_id)
    return {
        "sectors": sectors,
        "total_chunks": sum(s["count"] for s in sectors),
    }
