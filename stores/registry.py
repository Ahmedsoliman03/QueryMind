"""Plugin registry and factory functions for VectorStore and HistoryStore."""

from typing import Callable
from config import settings
from stores.history_base import HistoryStore
from stores.local_vector_store import LocalVectorStore
from stores.mongo_store import MongoHistoryStore
from stores.qdrant_store import QdrantVectorStore
from stores.sql_history_store import SQLHistoryStore
from stores.vector_base import VectorStore

_VECTOR_REGISTRY: dict[str, Callable[[], VectorStore]] = {
    "qdrant": QdrantVectorStore,
    "local": LocalVectorStore,
    "chroma": LocalVectorStore,
}

_HISTORY_REGISTRY: dict[str, Callable[[], HistoryStore]] = {
    "mongodb": MongoHistoryStore,
    "sql": SQLHistoryStore,
    "sqlite": SQLHistoryStore,
    "postgres": SQLHistoryStore,
    "postgresql": SQLHistoryStore,
    "mysql": SQLHistoryStore,
}


def register_vector_store(name: str, factory: Callable[[], VectorStore]) -> None:
    """Register a custom VectorStore adapter by name."""
    _VECTOR_REGISTRY[name.strip().lower()] = factory


def register_history_store(name: str, factory: Callable[[], HistoryStore]) -> None:
    """Register a custom HistoryStore adapter by name."""
    _HISTORY_REGISTRY[name.strip().lower()] = factory


def get_vector_store() -> VectorStore:
    """Return the configured VectorStore instance."""
    key = settings.VECTOR_STORE
    if key not in _VECTOR_REGISTRY:
        raise ValueError(f"Unsupported VECTOR_STORE '{key}'. Available: {list(_VECTOR_REGISTRY.keys())}")
    return _VECTOR_REGISTRY[key]()


def get_history_store() -> HistoryStore:
    """Return the configured HistoryStore instance."""
    key = settings.HISTORY_STORE
    if key not in _HISTORY_REGISTRY:
        raise ValueError(f"Unsupported HISTORY_STORE '{key}'. Available: {list(_HISTORY_REGISTRY.keys())}")
    return _HISTORY_REGISTRY[key]()
