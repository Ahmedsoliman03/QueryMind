"""Chat endpoint: POST /api/chat/."""

from fastapi import APIRouter, HTTPException, Request

from api.quota import check_and_increment_question, resolve_visitor_id
from api.schemas import ChatRequest, ChatResponse, SourceCitation
from config import settings

router = APIRouter(prefix="/api", tags=["Chat"])


@router.post(
    "/chat/",
    response_model=ChatResponse,
    summary="Ask a question with sector-filtered RAG retrieval and MongoDB logging",
)
async def chat_endpoint(payload: ChatRequest, request: Request) -> ChatResponse:
    """Perform sector-filtered vector search, generate grounded answer, and log to MongoDB."""
    engine = getattr(request.app.state, "rag_engine", None)
    if engine is None:
        raise HTTPException(status_code=500, detail="RAG Engine is not initialized.")

    visitor_id = resolve_visitor_id(request) if settings.PLAYGROUND_MODE else None
    if visitor_id:
        check_and_increment_question(visitor_id)

    try:
        result = engine.answer(
            query=payload.query.strip(),
            sector=payload.sector.strip() or "all",
            session_id=payload.session_id,
            mode=payload.mode,
            tenant_id=payload.tenant_id,
            visitor_id=visitor_id,
        )
        return ChatResponse(
            session_id=result["session_id"],
            sector=result["sector"],
            answer=result["answer"],
            sources=[SourceCitation(**s) for s in result["sources"]],
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Chat processing failed: {exc}") from exc
