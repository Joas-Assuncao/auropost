from __future__ import annotations

import asyncio
import os

import httpx

from src.infra.gateways.image.base import GeneratedImage, ImageProvider, ReferenceImage
from src.infra.gateways.secrets.ssm import SecretGroup, get_secret


def _download_bytes(url: str) -> bytes:
    with httpx.Client(timeout=60) as client:
        response = client.get(url)
        response.raise_for_status()
        return response.content


class HiggsfieldProvider(ImageProvider):
    _DEFAULT_MODEL = "bytedance/seedream/v4/text-to-image"

    def __init__(self, model: str | None = None) -> None:
        import higgsfield_client  # noqa: PLC0415

        hf_key = get_secret(SecretGroup.LLM, "hf-api-key")
        hf_secret = get_secret(SecretGroup.LLM, "hf-api-secret")
        if not hf_key or not hf_secret:
            raise RuntimeError("HF_API_KEY and HF_API_SECRET must be set")
        os.environ["HF_API_KEY"] = hf_key
        os.environ["HF_API_SECRET"] = hf_secret
        self._client = higgsfield_client
        self._model = model or self._DEFAULT_MODEL

    def generate_batch(
        self, prompt: str, n: int, references: list[ReferenceImage] | None = None
    ) -> list[GeneratedImage]:
        results: list[GeneratedImage] = []
        for _ in range(n):
            result = asyncio.run(
                self._client.subscribe_async(
                    self._model,
                    arguments={
                        "prompt": prompt,
                        "resolution": "2K",
                        "aspect_ratio": "1:1",
                        "camera_fixed": True,
                    },
                )
            )
            url = result["images"][0]["url"]
            data = _download_bytes(url)
            results.append(GeneratedImage(data=data, model=self._model))
        return results
