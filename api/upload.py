"""Upload PDF endpoint: POST /api/upload-pdf/."""

import tempfile
from pathlib import Path
from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile

from api.quota import check_and_increment_upload, resolve_visitor_id
from api.schemas import UploadPDFResponse
from config import settings
from ingestion.ingest_pipeline import ingest_pdf
from stores.registry import get_history_store, get_vector_store

router = APIRouter(prefix="/api", tags=["Ingestion"])


@router.post(
    "/upload-pdf/",
    response_model=UploadPDFResponse,
    summary="Upload, parse, auto-classify (or tag), embed, and index a PDF",
)
async def upload_pdf(
    request: Request,
    file: UploadFile = File(..., description="PDF document to ingest"),
    sector: str = Form(
        default="auto",
        description="Business sector tag or 'auto' to auto-discover sectors via AI",
    ),
) -> UploadPDFResponse:
    """Accept a PDF upload, parse and vectorize its contents, and index into the vector store."""
    visitor_id = resolve_visitor_id(request) if settings.PLAYGROUND_MODE else None
    if visitor_id:
        check_and_increment_upload(visitor_id)
        try:
            get_vector_store().cleanup_expired(max_age_hours=24)
        except Exception:
            pass

    filename = file.filename or "uploaded.pdf"
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only .pdf files are supported.")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded PDF file is empty.")

    target_sector = (sector or "auto").strip() or "auto"
    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(content)
            tmp_path = Path(tmp.name)

        summary = ingest_pdf(tmp_path, sector_override=target_sector, visitor_id=visitor_id)
        chunks_indexed = int(summary["chunks_indexed"])
        if chunks_indexed == 0:
            raise HTTPException(status_code=400, detail="No extractable text found in the PDF.")

        detected = list(summary.get("sectors") or [target_sector])
        get_history_store().log_upload(filename=filename, sector=",".join(detected), chunk_count=chunks_indexed)

        return UploadPDFResponse(
            success=True,
            filename=filename,
            sector=detected[0] if len(detected) == 1 else "auto",
            sectors_detected=detected,
            pages_parsed=int(summary["pages_parsed"]),
            chunks_indexed=chunks_indexed,
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"PDF ingestion failed: {exc}") from exc
    finally:
        if tmp_path and tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
