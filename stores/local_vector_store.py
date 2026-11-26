"""Zero-setup local VectorStore adapter using NumPy cosine similarity + JSON persistence."""

import json
import uuid
from pathlib import Path
from typing import Any
import numpy as np

from config import settings
from stores.vector_base import VectorStore


class LocalVectorStore(VectorStore):
    """Lightweight persistent local vector store requiring zero external accounts."""

    def __init__(self, persist_path: str | Path | None = None) -> None:
        default_file = Path(settings.CHROMA_PERSIST_DIR) / "local_vectors.json"
        self.persist_path = Path(persist_path) if persist_path else default_file
        self._records: dict[str, dict[str, Any]] = {}
        self._load()

    def _load(self) -> None:
        if self.persist_path.exists():
            try:
                data = json.loads(self.persist_path.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    self._records = data
            except Exception:
                self._records = {}

    def _save(self) -> None:
        self.persist_path.parent.mkdir(parents=True, exist_ok=True)
        self.persist_path.write_text(json.dumps(self._records), encoding="utf-8")

    def ensure_collection(self) -> None:
        self.persist_path.parent.mkdir(parents=True, exist_ok=True)

    def upsert(self, vectors: list[list[float]], payloads: list[dict[str, Any]]) -> int:
        if len(vectors) != len(payloads):
            raise ValueError("vectors and payloads must have the same length")
        for vec, payload in zip(vectors, payloads):
            key = f"{payload.get('source_file', '')}:{payload.get('item_id', '')}:{payload.get('chunk_index', 0)}"
            point_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, key))
            self._records[point_id] = {"vector": vec, "payload": payload}
        self._save()
        return len(vectors)

    def search(
        self,
        query_vector: list[float],
        sector_filter: str | None = None,
        top_k: int = 8,
        visitor_id: str | None = None,
    ) -> list[dict[str, Any]]:
        candidates = []
        for rec in self._records.values():
            payload = rec["payload"]
            if visitor_id and payload.get("visitor_id") != visitor_id:
                continue
            if sector_filter and sector_filter.lower() != "all":
                if payload.get("sector") != sector_filter:
                    continue
            candidates.append(rec)

        if not candidates:
            return []

        q = np.asarray(query_vector, dtype=np.float32)
        q_norm = np.linalg.norm(q) + 1e-10
        mat = np.asarray([c["vector"] for c in candidates], dtype=np.float32)
        norms = np.linalg.norm(mat, axis=1) + 1e-10
        scores = (mat @ q) / (norms * q_norm)

        top_indices = np.argsort(scores)[::-1][:top_k]
        results: list[dict[str, Any]] = []
        for idx in top_indices:
            p = candidates[int(idx)]["payload"]
            results.append(
                {
                    "score": round(float(scores[int(idx)]), 4),
                    "item_id": p.get("item_id"),
                    "sector": p.get("sector"),
                    "source_file": p.get("source_file"),
                    "chunk_index": p.get("chunk_index"),
                    "content": p.get("content", ""),
                }
            )
        return results

    def list_sectors(self, visitor_id: str | None = None) -> list[dict[str, Any]]:
        counts: dict[str, int] = {}
        for rec in self._records.values():
            if visitor_id and rec["payload"].get("visitor_id") != visitor_id:
                continue
            sec = str(rec["payload"].get("sector") or "general")
            counts[sec] = counts.get(sec, 0) + 1
        return [{"name": k, "count": v} for k, v in sorted(counts.items())]

    def count(self) -> int:
        return len(self._records)

    def cleanup_expired(self, max_age_hours: int = 24) -> int:
        import time

        cutoff = int(time.time()) - (max_age_hours * 3600)
        expired_ids = [
            pid
            for pid, rec in self._records.items()
            if rec["payload"].get("is_playground") and int(rec["payload"].get("indexed_at") or 0) < cutoff
        ]
        for pid in expired_ids:
            del self._records[pid]
        if expired_ids:
            self._save()
        return len(expired_ids)
