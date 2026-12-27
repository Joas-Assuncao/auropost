"""OpenAI implementation of EmbeddingProvider. All openai embedding calls isolated here."""
from __future__ import annotations

import logging

import openai

from src.infra.gateways.ai.embedding_base import EmbeddingProvider
from src.infra.gateways.secrets.ssm import SecretGroup, get_secret

logger = logging.getLogger(__name__)

_MODEL = "text-embedding-3-small"
_DIMENSIONS = 1536

_client: openai.OpenAI | None = None


def _get_client() -> openai.OpenAI:
    global _client
    if _client is None:
        _client = openai.OpenAI(api_key=get_secret(SecretGroup.LLM, "openai-api-key"))
    return _client


class OpenAIEmbeddingProvider(EmbeddingProvider):
    @property
    def dimensions(self) -> int:
        return _DIMENSIONS

    def generate(self, text: str) -> list[float] | None:
        if not text or not text.strip():
            return None
        try:
            response = _get_client().embeddings.create(
                model=_MODEL,
                input=text.strip(),
                dimensions=_DIMENSIONS,
            )
            return response.data[0].embedding
        except Exception:
            logger.exception("Failed to generate embedding (first 100 chars): %.100s", text)
            return None
