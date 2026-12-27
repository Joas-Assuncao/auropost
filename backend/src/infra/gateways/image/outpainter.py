from __future__ import annotations

import base64
import io
import logging
import os

import openai
from PIL import Image

from src.infra.gateways.secrets.ssm import SecretGroup, get_secret

logger = logging.getLogger(__name__)

# Público — exposto para o caller (adapter_service.py) anexar aos metadados da variante.
OUTPAINT_MODEL = os.environ.get("OUTPAINT_MODEL", "gpt-image-1")
_MODEL = OUTPAINT_MODEL
_QUALITY = os.environ.get("OUTPAINT_QUALITY", "low")

_client: openai.OpenAI | None = None


def _get_client() -> openai.OpenAI:
    global _client
    if _client is None:
        _client = openai.OpenAI(api_key=get_secret(SecretGroup.LLM, "openai-api-key"))
    return _client


def outpaint_to_aspect(image_bytes: bytes, platform: str) -> bytes:
    """Expand image to target aspect ratio via OpenAI image edit (inpainting).

    For instagram 4:5: source is 1:1 → generate a 1024x1536 canvas with the
    original pasted centred and transparent bands above/below, then crop to 4:5.
    Returns JPEG bytes of the final image.
    """
    from src.infra.gateways.image.smartcrop_runner import PLATFORM_ASPECTS

    target_w_ratio, target_h_ratio = PLATFORM_ASPECTS[platform]

    src = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    src_w, src_h = src.size
    logger.info("outpaint: source size=%sx%s", src_w, src_h)

    canvas_w, canvas_h = 1024, 1536
    scaled = src.resize((canvas_w, int(src_h * canvas_w / src_w)), Image.LANCZOS)
    scaled_h = scaled.height

    canvas = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    offset_y = (canvas_h - scaled_h) // 2
    canvas.paste(scaled.convert("RGBA"), (0, offset_y))
    logger.info(
        "outpaint: canvas size=%sx%s, scaled_h=%s, offset_y=%s",
        canvas_w, canvas_h, scaled_h, offset_y,
    )

    mask = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    keep = Image.new("RGBA", (canvas_w, scaled_h), (0, 0, 0, 255))
    mask.paste(keep, (0, offset_y))

    canvas_buf = io.BytesIO()
    canvas.save(canvas_buf, format="PNG")
    canvas_buf.seek(0)
    canvas_buf.name = "canvas.png"

    mask_buf = io.BytesIO()
    mask.save(mask_buf, format="PNG")
    mask_buf.seek(0)
    mask_buf.name = "mask.png"

    response = _get_client().images.edit(
        model=_MODEL,
        image=canvas_buf,
        mask=mask_buf,
        prompt="Seamlessly extend the background of the image vertically, keeping the same style, lighting, and colours. Do not add new subjects.",
        size=f"{canvas_w}x{canvas_h}",
        quality=_QUALITY,
    )
    edited = Image.open(io.BytesIO(base64.b64decode(response.data[0].b64_json))).convert("RGB")
    logger.info("outpaint: openai edit returned size=%sx%s", edited.width, edited.height)

    if edited.size != (canvas_w, canvas_h):
        logger.warning(
            "outpaint: openai edit ignored requested size, expected=%sx%s got=%sx%s",
            canvas_w, canvas_h, edited.width, edited.height,
        )
        raise RuntimeError(
            f"outpaint: unexpected size from openai edit: expected {canvas_w}x{canvas_h}, "
            f"got {edited.width}x{edited.height}"
        )

    final_h = int(canvas_w * target_h_ratio / target_w_ratio)
    crop_offset = (canvas_h - final_h) // 2
    final = edited.crop((0, crop_offset, canvas_w, crop_offset + final_h))
    logger.info("outpaint: final size=%sx%s", final.width, final.height)

    out = io.BytesIO()
    final.save(out, format="JPEG", quality=92)
    return out.getvalue()
