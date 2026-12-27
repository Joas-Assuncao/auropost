from __future__ import annotations

import os

from src.infra.gateways.image.base import ImageProvider
from src.infra.gateways.image.catalog import resolve_image_model
from src.infra.gateways.image.fallback_provider import FallbackImageProvider

_PROVIDER_MAP = {
    "higgsfield": "src.infra.gateways.image.higgsfield_provider.HiggsfieldProvider",
    "gemini": "src.infra.gateways.image.gemini_provider.GeminiProvider",
    "grok": "src.infra.gateways.image.grok_provider.GrokProvider",
    "gpt": "src.infra.gateways.image.gpt_provider.GptImageProvider",
}


def _load_provider(name: str, model: str | None = None) -> ImageProvider:
    dotpath = _PROVIDER_MAP.get(name)
    if not dotpath:
        raise ValueError(f"Unknown image provider: '{name}'. Valid values: {list(_PROVIDER_MAP)}")
    module_path, class_name = dotpath.rsplit(".", 1)
    import importlib  # noqa: PLC0415

    module = importlib.import_module(module_path)
    provider_cls = getattr(module, class_name)
    return provider_cls(model=model) if model else provider_cls()


_FALLBACK_ORDER = ["gemini", "gpt", "grok", "higgsfield"]


def get_image_provider(image_model_id: str | None = None) -> ImageProvider:
    if image_model_id:
        option = resolve_image_model(image_model_id)
        return FallbackImageProvider(
            [(option.provider, lambda opt=option: _load_provider(opt.provider, opt.model))]
        )

    principal = os.environ.get("IMAGE_PROVIDER", "gemini").strip().lower()
    if principal not in _PROVIDER_MAP:
        raise ValueError(f"Unknown IMAGE_PROVIDER: '{principal}'. Valid values: {list(_PROVIDER_MAP)}")
    ordered = [principal] + [p for p in _FALLBACK_ORDER if p != principal]
    factories = [(name, lambda n=name: _load_provider(n)) for name in ordered]
    return FallbackImageProvider(factories)
