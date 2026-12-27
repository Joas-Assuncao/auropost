from __future__ import annotations

import logging
from collections.abc import Callable

from src.infra.gateways.image.base import GeneratedImage, ImageProvider, ReferenceImage

logger = logging.getLogger(__name__)

# Provider names (as registered in factory._PROVIDER_MAP) known to accept a
# reference image. Kept here instead of instantiating providers to check
# `supports_reference`, since instantiation may hit secrets/SDK setup.
REFERENCE_CAPABLE_PROVIDERS = {"gemini"}


class AllImageProvidersFailedError(Exception):
    pass


class FallbackImageProvider(ImageProvider):
    def __init__(self, factories: list[tuple[str, Callable[[], ImageProvider]]]) -> None:
        self._factories = factories

    def generate_batch(
        self, prompt: str, n: int, references: list[ReferenceImage] | None = None
    ) -> list[GeneratedImage]:
        ordered = self._factories
        if references:
            capable = [f for f in self._factories if f[0] in REFERENCE_CAPABLE_PROVIDERS]
            incapable = [f for f in self._factories if f[0] not in REFERENCE_CAPABLE_PROVIDERS]
            ordered = capable + incapable

        last_error: Exception | None = None
        for name, build in ordered:
            capable = name in REFERENCE_CAPABLE_PROVIDERS
            try:
                provider = build()
                if not references:
                    return provider.generate_batch(prompt, n)
                if not capable:
                    logger.warning(
                        "ImageProvider %s does not support reference images; "
                        "anchor image will be discarded for this attempt",
                        name,
                    )
                    return provider.generate_batch(prompt, n)
                return provider.generate_batch(prompt, n, references=references)
            except Exception as exc:
                logger.warning("ImageProvider %s failed: %s", name, exc, exc_info=True)
                last_error = exc
        raise AllImageProvidersFailedError(
            f"All image providers failed. Last error: {last_error}"
        )
