"""Adapta uma imagem base para o aspect ratio de uma plataforma (smartcrop → outpaint → manual)."""

from __future__ import annotations

import io
import logging

from PIL import Image

from src.infra.gateways.image.outpainter import OUTPAINT_MODEL, outpaint_to_aspect
from src.infra.gateways.image.smartcrop_runner import (
    PLATFORM_ASPECTS,
    crop_to_aspect,
    needs_fallback,
)

logger = logging.getLogger(__name__)

SUPPORTED_PLATFORMS = {"instagram"}

# Se a fonte já está a até 1% do aspect ratio alvo (ex.: geração já em 4:5),
# não vale a pena rodar smartcrop nem outpaint — mantém a imagem inteira.
_EXACT_MATCH_TOLERANCE = 0.01


def adapt(image_bytes: bytes, platform: str, crop_box: dict | None = None) -> dict:
    """Adapt image to platform aspect ratio.

    Returns dict with keys: image_bytes, method, crop_box, model (model is
    only set when method == 'outpaint', since smartcrop/manual don't call an
    image generation model).
    If crop_box is provided, applies manual crop directly.
    """
    if platform not in SUPPORTED_PLATFORMS:
        raise ValueError(f"Unsupported platform for adaptation: {platform}")

    if crop_box is not None:
        result_bytes = _apply_manual_crop(image_bytes, crop_box)
        return {"image_bytes": result_bytes, "method": "manual", "crop_box": crop_box, "model": None}

    if _already_matches_aspect(image_bytes, platform):
        logger.info("source already matches target aspect ratio, skipping smartcrop/outpaint")
        result_bytes = _reencode_jpeg(image_bytes)
        return {"image_bytes": result_bytes, "method": "smartcrop", "crop_box": None, "model": None}

    try:
        cropped_bytes, box, score = crop_to_aspect(image_bytes, platform)
    except Exception:
        logger.exception("smartcrop failed, falling back to outpainting")
        result_bytes = _run_outpainting(image_bytes, platform)
        return {"image_bytes": result_bytes, "method": "outpaint", "crop_box": None, "model": OUTPAINT_MODEL}

    if needs_fallback(score):
        logger.info("smartcrop score %.3f below threshold, using outpainting", score)
        result_bytes = _run_outpainting(image_bytes, platform)
        return {"image_bytes": result_bytes, "method": "outpaint", "crop_box": None, "model": OUTPAINT_MODEL}

    logger.info("smartcrop applied with score %.3f", score)
    return {"image_bytes": cropped_bytes, "method": "smartcrop", "crop_box": box, "model": None}


def _already_matches_aspect(image_bytes: bytes, platform: str) -> bool:
    target_w, target_h = PLATFORM_ASPECTS[platform]
    img = Image.open(io.BytesIO(image_bytes))
    src_w, src_h = img.size
    diff = abs((src_w / src_h) - (target_w / target_h)) / (target_w / target_h)
    return diff <= _EXACT_MATCH_TOLERANCE


def _reencode_jpeg(image_bytes: bytes) -> bytes:
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=92)
    return buf.getvalue()


def _run_outpainting(image_bytes: bytes, platform: str) -> bytes:
    try:
        return outpaint_to_aspect(image_bytes, platform)
    except Exception:
        logger.exception("outpainting failed, falling back to smartcrop without score check")
        cropped_bytes, box, _ = crop_to_aspect(image_bytes, platform)
        return cropped_bytes


def _apply_manual_crop(image_bytes: bytes, crop_box: dict) -> bytes:
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    x, y, w, h = crop_box["x"], crop_box["y"], crop_box["width"], crop_box["height"]
    cropped = img.crop((x, y, x + w, y + h))
    buf = io.BytesIO()
    cropped.save(buf, format="JPEG", quality=92)
    return buf.getvalue()
