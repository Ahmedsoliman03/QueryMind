"""Text chunking utilities supporting structured items and configurable sliding-window fallback."""

import re
from typing import Any

from config import settings

ITEM_PATTERN = re.compile(
    r"(\[(?:GS|ITEM)-\d{4}\]\s*\[Sector:\s*[a-zA-Z0-9_]+\].*?)(?=\[(?:GS|ITEM)-\d{4}\]|\Z)",
    re.DOTALL,
)


def chunk_text(
    text: str,
    chunk_size: int | None = None,
    overlap: int | None = None,
) -> list[str]:
    """Split arbitrary text into overlapping word-based context windows."""
    c_size = chunk_size or settings.CHUNK_SIZE
    c_overlap = overlap if overlap is not None else settings.CHUNK_OVERLAP

    words = text.split()
    if not words:
        return []
    if len(words) <= c_size:
        return [" ".join(words)]

    step = max(1, c_size - c_overlap)
    chunks: list[str] = []
    for start in range(0, len(words), step):
        window = words[start : start + c_size]
        if window:
            chunks.append(" ".join(window))
        if start + c_size >= len(words):
            break
    return chunks


def extract_structured_items(pages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Extract discrete [GS/ITEM-XXXX] items if present, otherwise fall back to sliding-window chunking."""
    full_text = "\n".join(p["raw_text"] for p in pages)
    source_file = pages[0]["source_file"] if pages else "unknown.pdf"

    matches = ITEM_PATTERN.findall(full_text)
    if matches:
        items: list[dict[str, Any]] = []
        for idx, raw_item in enumerate(matches):
            cleaned = " ".join(raw_item.split())
            id_match = re.search(r"\[((?:GS|ITEM)-\d{4})\]", cleaned)
            sector_match = re.search(r"\[Sector:\s*([a-zA-Z0-9_]+)\]", cleaned)
            items.append(
                {
                    "item_id": id_match.group(1) if id_match else f"ITEM-{idx + 1:04d}",
                    "sector": sector_match.group(1) if sector_match else None,
                    "content": cleaned,
                    "source_file": source_file,
                    "page_num": None,
                    "chunk_index": idx,
                }
            )
        return items

    chunks: list[dict[str, Any]] = []
    chunk_idx = 0
    for page in pages:
        for text_chunk in chunk_text(page["raw_text"]):
            chunks.append(
                {
                    "item_id": f"{source_file}-P{page['page_num']}-C{chunk_idx + 1}",
                    "sector": None,
                    "content": text_chunk,
                    "source_file": source_file,
                    "page_num": page["page_num"],
                    "chunk_index": chunk_idx,
                }
            )
            chunk_idx += 1
    return chunks
