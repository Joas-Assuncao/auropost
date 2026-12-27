from __future__ import annotations

import os

import httpx

from src.infra.gateways.image.base import GeneratedImage, ImageProvider, ReferenceImage
from src.infra.gateways.secrets.ssm import SecretGroup, get_secret

_DEFAULT_MODEL = "grok-imagine-image"


def _download_bytes(url: str) -> bytes:
    with httpx.Client(timeout=60) as client:
        response = client.get(url)
        response.raise_for_status()
        return response.content


class GrokProvider(ImageProvider):
    def __init__(self, model: str | None = None) -> None:
        import xai_sdk  # noqa: PLC0415

        self._client = xai_sdk.Client(api_key=get_secret(SecretGroup.LLM, "grok-api-key"))
        self._model = model or os.environ.get("GROK_IMAGE_MODEL", _DEFAULT_MODEL)

    def generate_batch(
        self, prompt: str, n: int, references: list[ReferenceImage] | None = None
    ) -> list[GeneratedImage]:
        responses = self._client.image.sample_batch(
            prompt=prompt,
            model=self._model,
            n=n,
        )
        return [
            GeneratedImage(data=_download_bytes(image.url), model=self._model)
            for image in responses
        ]
