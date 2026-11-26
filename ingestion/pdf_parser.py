"""PDF text extraction utilities using pdfplumber."""

from pathlib import Path
from typing import Any
import pdfplumber


def extract_text_from_pdf(file_path: str | Path) -> list[dict[str, Any]]:
    """Extract text page-by-page from a PDF file.

    Args:
        file_path: Path to the PDF file.

    Returns:
        List of dicts with keys: page_num, raw_text, source_file.
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"PDF file not found: {path}")

    pages: list[dict[str, Any]] = []
    with pdfplumber.open(path) as pdf:
        for idx, page in enumerate(pdf.pages, start=1):
            text = (page.extract_text() or "").strip()
            if text:
                pages.append(
                    {
                        "page_num": idx,
                        "raw_text": text,
                        "source_file": path.name,
                    }
                )
    return pages
