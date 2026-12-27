from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ImageModelOption:
    id: str
    provider: str
    model: str | None
    label: str
    supports_reference: bool


IMAGE_MODEL_CATALOG: tuple[ImageModelOption, ...] = (
    ImageModelOption(
        id="gemini:gemini-2.5-flash-image",
        provider="gemini",
        model="gemini-2.5-flash-image",
        label="Gemini 2.5 Flash Image",
        supports_reference=True,
    ),
    ImageModelOption(
        id="gemini:gemini-3-pro-image-preview",
        provider="gemini",
        model="gemini-3-pro-image-preview",
        label="Gemini 3 Pro Image (preview)",
        supports_reference=True,
    ),
    ImageModelOption(
        id="gpt:gpt-image-1",
        provider="gpt",
        model="gpt-image-1",
        label="GPT Image 1",
        supports_reference=False,
    ),
    ImageModelOption(
        id="gpt:gpt-image-2",
        provider="gpt",
        model="gpt-image-2",
        label="GPT Image 2",
        supports_reference=False,
    ),
    ImageModelOption(
        id="grok:grok-imagine-image",
        provider="grok",
        model="grok-imagine-image",
        label="Grok Imagine",
        supports_reference=False,
    ),
    ImageModelOption(
        id="higgsfield:seedream-v4",
        provider="higgsfield",
        model="bytedance/seedream/v4/text-to-image",
        label="Higgsfield Seedream v4",
        supports_reference=False,
    ),
)

_CATALOG_BY_ID = {option.id: option for option in IMAGE_MODEL_CATALOG}


def resolve_image_model(option_id: str) -> ImageModelOption:
    option = _CATALOG_BY_ID.get(option_id)
    if option is None:
        raise ValueError(
            f"Unknown image model option: '{option_id}'. Valid values: {list(_CATALOG_BY_ID)}"
        )
    return option
