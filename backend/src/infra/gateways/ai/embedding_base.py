"""Abstract interface for embedding providers.

To add a new provider (e.g. Cohere, Voyage):
  1. Implement EmbeddingProvider in shared/ai/<name>_embedding_provider.py
  2. Register it in shared/ai/embedding_factory.py
  3. Set EMBEDDING_PROVIDER=<name> in env
"""
from __future__ import annotations

from abc import ABC, abstractmethod


class EmbeddingProvider(ABC):
    @property
    @abstractmethod
    def dimensions(self) -> int:
        """Number of dimensions produced by this provider."""

    @abstractmethod
    def generate(self, text: str) -> list[float] | None:
        """Generate an embedding vector. Returns None on error to avoid blocking callers."""
