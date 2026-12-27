"""Public API for generating embeddings. Provider is selected via EMBEDDING_PROVIDER env var."""
from __future__ import annotations

from src.infra.gateways.ai.embedding_factory import get_embedding_provider


def generate_embedding(text: str) -> list[float] | None:
    return get_embedding_provider().generate(text)
