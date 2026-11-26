"""Optional API key guard for self-hosted production deployments."""

from fastapi import Header, HTTPException
from config import settings


async def verify_api_key(x_api_key: str | None = Header(default=None, alias="X-API-Key")) -> None:
    """Enforce X-API-Key header only when API_ACCESS_KEY is configured in .env."""
    if not settings.API_ACCESS_KEY:
        return
    if not x_api_key or x_api_key != settings.API_ACCESS_KEY:
        raise HTTPException(status_code=401, detail="Invalid or missing X-API-Key header.")
