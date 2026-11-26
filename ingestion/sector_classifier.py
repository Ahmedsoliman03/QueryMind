"""Auto-Sector Discovery: classify unlabelled PDF chunks into 3-5 business sectors via LLM."""

import json
import re
from typing import Any
from google import genai

from config import settings


def _clean_sector_name(name: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_]+", "_", name.strip().lower()).strip("_")
    return cleaned or "general"


def discover_and_assign_sectors(items: list[dict[str, Any]]) -> list[str]:
    """Discover 3-5 business sectors from sample chunks and assign every chunk to one.

    Mutates each item['sector'] in place and returns the sorted list of unique sectors.
    """
    if not items:
        return []

    if not settings.GEMINI_API_KEY:
        for item in items:
            item["sector"] = "general"
        return ["general"]

    client = genai.Client(api_key=settings.GEMINI_API_KEY)

    # 1. Sample up to 12 evenly-spaced chunks to discover 3-5 clean snake_case sectors
    step = max(1, len(items) // 12)
    sample_texts = [items[i]["content"][:300] for i in range(0, len(items), step)][:12]
    sample_block = "\n---\n".join(sample_texts)

    try:
        disc_resp = client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=(
                f"Analyze these excerpts from {settings.BUSINESS_NAME} and propose 3 to 5 concise, "
                "descriptive business sector names in lowercase snake_case (e.g., pricing_plans, customer_support, "
                "operations_rules). Return ONLY a JSON array of strings, nothing else.\n\n"
                f"{sample_block}"
            ),
        )
        raw_json = re.search(r"\[.*\]", (disc_resp.text or "").strip(), re.DOTALL)
        sectors = [_clean_sector_name(s) for s in json.loads(raw_json.group(0))] if raw_json else []
        sectors = [s for s in dict.fromkeys(sectors) if s][:5]
    except Exception:
        sectors = []

    if not sectors:
        for item in items:
            item["sector"] = "general"
        return ["general"]

    # 2. Assign chunks in batches of 40
    batch_size = 40
    for start in range(0, len(items), batch_size):
        batch = items[start : start + batch_size]
        numbered = "\n".join(
            f"{idx}: {it['content'][:220]}" for idx, it in enumerate(batch)
        )
        try:
            cls_resp = client.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=(
                    f"Classify each numbered excerpt into ONE of these sectors: {sectors}.\n"
                    "Return ONLY a JSON array of strings of the exact same length and order as the excerpts.\n\n"
                    f"{numbered}"
                ),
            )
            arr_match = re.search(r"\[.*\]", (cls_resp.text or "").strip(), re.DOTALL)
            assigned = json.loads(arr_match.group(0)) if arr_match else []
        except Exception:
            assigned = []

        for idx, item in enumerate(batch):
            chosen = _clean_sector_name(assigned[idx]) if idx < len(assigned) else sectors[0]
            item["sector"] = chosen if chosen in sectors else sectors[0]

    return sorted({str(it["sector"]) for it in items if it.get("sector")})
