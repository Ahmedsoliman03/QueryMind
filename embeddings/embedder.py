"""Hugging Face sentence-transformers embedding module."""

from functools import lru_cache
from sentence_transformers import SentenceTransformer

from config import settings


@lru_cache(maxsize=1)
def get_embedder_model() -> SentenceTransformer:
    """Load and cache the SentenceTransformer model."""
    return SentenceTransformer(settings.EMBEDDING_MODEL)


def generate_embedding(text: str) -> list[float]:
    """Generate a 384-dim normalized embedding vector for a single string."""
    model = get_embedder_model()
    vector = model.encode(text, normalize_embeddings=True)
    return vector.tolist()


def generate_batch_embeddings(texts: list[str], batch_size: int = 64) -> list[list[float]]:
    """Generate 384-dim normalized embedding vectors for a batch of texts."""
    if not texts:
        return []
    model = get_embedder_model()
    vectors = model.encode(texts, batch_size=batch_size, normalize_embeddings=True, show_progress_bar=False)
    return [v.tolist() for v in vectors]
