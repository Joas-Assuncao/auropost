from __future__ import annotations

import base64
import os

import openai

from src.infra.gateways.image.base import GeneratedImage, ImageProvider, ReferenceImage
from src.infra.gateways.secrets.ssm import SecretGroup, get_secret

_DEFAULT_MODEL = "gpt-image-1"
# Retrato (2:3) casa com o crop 4:5 do feed do Instagram/Facebook/LinkedIn sem
# precisar de outpaint — a OpenAI só aceita 1024x1024 | 1024x1536 | 1536x1024.
_DEFAULT_SIZE = "1024x1536"

_client: openai.OpenAI | None = None


def _get_client() -> openai.OpenAI:
    global _client
    if _client is None:
        _client = openai.OpenAI(api_key=get_secret(SecretGroup.LLM, "openai-api-key"))
    return _client


class GptImageProvider(ImageProvider):
    def __init__(self, model: str | None = None) -> None:
        self._client = _get_client()
        self._model = model or os.environ.get("GPT_IMAGE_MODEL", _DEFAULT_MODEL)
        self._quality = os.environ.get("GPT_IMAGE_QUALITY", "low")
        self._size = os.environ.get("GPT_IMAGE_SIZE", _DEFAULT_SIZE)

    def generate_batch(
        self, prompt: str, n: int, references: list[ReferenceImage] | None = None
    ) -> list[GeneratedImage]:
        response = self._client.images.generate(
            model=self._model,
            prompt=prompt,
            n=n,
            size=self._size,
            quality=self._quality,
        )
        return [
            GeneratedImage(
                data=base64.b64decode(item.b64_json),
                model=self._model,
            )
            for item in response.data
        ]
