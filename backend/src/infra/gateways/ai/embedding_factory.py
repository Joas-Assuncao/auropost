"""Factory for EmbeddingProvider. Select provider via EMBEDDING_PROVIDER env var."""
from __future__ import annotations

import os

from src.infra.gateways.ai.embedding_base import EmbeddingProvider


def get_embedding_provider() -> EmbeddingProvider:
    provider = os.environ.get("EMBEDDING_PROVIDER", "openai").lower()
    if provider == "openai":
        from src.infra.gateways.ai.openai_embedding_provider import (
            OpenAIEmbeddingProvider,
        )
        return OpenAIEmbeddingProvider()
    raise ValueError(f"Unknown EMBEDDING_PROVIDER: '{provider}'. Valid values: openai")
