from __future__ import annotations

import os

from src.infra.gateways.image.base import GeneratedImage, ImageProvider, ReferenceImage
from src.infra.gateways.secrets.ssm import SecretGroup, get_secret

_DEFAULT_MODEL = "gemini-2.5-flash-image"
# Retrato (4:5) casa com o crop do feed do Instagram/Facebook/LinkedIn sem
# precisar de outpaint.
_DEFAULT_ASPECT_RATIO = "4:5"


class GeminiProvider(ImageProvider):
    supports_reference = True

    def __init__(self, model: str | None = None) -> None:
        from google import genai  # noqa: PLC0415
        from google.genai import types  # noqa: PLC0415

        self._types = types
        self._client = genai.Client(api_key=get_secret(SecretGroup.LLM, "gemini-api-key"))
        self._model = model or os.environ.get("GEMINI_IMAGE_MODEL", _DEFAULT_MODEL)
        self._aspect_ratio = os.environ.get("GEMINI_IMAGE_ASPECT_RATIO", _DEFAULT_ASPECT_RATIO)

    def generate_batch(
        self, prompt: str, n: int, references: list[ReferenceImage] | None = None
    ) -> list[GeneratedImage]:
        contents: str | list = prompt
        if references:
            reference_parts: list = []
            for ref in references:
                if ref.label:
                    reference_parts.append(self._types.Part.from_text(text=f"Reference — {ref.label}:"))
                reference_parts.append(self._types.Part.from_bytes(data=ref.data, mime_type=ref.mime))
            contents = reference_parts + [prompt]

        results: list[GeneratedImage] = []
        for _ in range(n):
            response = self._client.models.generate_content(
                model=self._model,
                contents=contents,
                config=self._types.GenerateContentConfig(
                    response_modalities=["IMAGE"],
                    image_config=self._types.ImageConfig(
                        aspect_ratio=self._aspect_ratio,
                    ),
                ),
            )
            for part in response.candidates[0].content.parts:
                if part.inline_data is not None:
                    results.append(
                        GeneratedImage(
                            data=part.inline_data.data,
                            model=self._model,
                            mime=part.inline_data.mime_type or "image/png",
                        )
                    )
                    break
        return results
