"""Pydantic request and response schemas for the GymSpot RAG API."""

from typing import Any, Literal
from pydantic import BaseModel, Field


class SourceCitation(BaseModel):
    item_id: str | None = None
    sector: str | None = None
    source_file: str | None = None
    chunk_index: int | None = None
    score: float | None = None
    content: str


class ChatRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=2000, description="User question")
    sector: str = Field(
        default="all",
        description="Target business sector or 'all'",
    )
    session_id: str | None = Field(default=None, description="Optional existing chat session ID")
    mode: Literal["pdf", "database", "auto"] = Field(
        default="pdf",
        description="Knowledge source mode: 'pdf', 'database' (live SQL), or 'auto'",
    )
    tenant_id: str | None = Field(
        default=None,
        description="Optional tenant/owner ID for row-level filtering in Live Database Mode",
    )


class ChatResponse(BaseModel):
    session_id: str
    sector: str
    answer: str
    sources: list[SourceCitation]


class UploadPDFResponse(BaseModel):
    success: bool
    filename: str
    sector: str
    sectors_detected: list[str] = Field(default_factory=list)
    pages_parsed: int
    chunks_indexed: int


class HistoryResponse(BaseModel):
    session_id: str
    messages: list[dict[str, Any]]
