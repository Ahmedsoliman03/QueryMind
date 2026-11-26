"""History endpoint: GET /api/history/{session_id}."""

from fastapi import APIRouter, HTTPException

from api.schemas import HistoryResponse
from stores.registry import get_history_store

router = APIRouter(prefix="/api", tags=["History"])


@router.get(
    "/history/{session_id}",
    response_model=HistoryResponse,
    summary="Retrieve persisted chat history for a session",
)
async def get_history(session_id: str) -> HistoryResponse:
    """Return chronological chat messages for the given session_id."""
    try:
        messages = get_history_store().get_session_history(session_id=session_id)
        return HistoryResponse(session_id=session_id, messages=messages)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to fetch history: {exc}") from exc
