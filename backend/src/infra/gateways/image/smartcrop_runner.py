from __future__ import annotations

import io
import os

from PIL import Image

_FALLBACK_THRESHOLD = float(os.environ.get("SMARTCROP_FALLBACK_THRESHOLD", "0.5"))

# Target aspect ratios per platform (width, height)
PLATFORM_ASPECTS: dict[str, tuple[int, int]] = {
    "instagram": (4, 5),
}


def crop_to_aspect(image_bytes: bytes, platform: str) -> tuple[bytes, dict, float]:
    """Smartcrop image to target aspect ratio.

    Returns (cropped_bytes, crop_box, score).
    score < _FALLBACK_THRESHOLD means outpainting is preferred.
    """
    import smartcrop

    aspect = PLATFORM_ASPECTS[platform]
    target_w, target_h = aspect

    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    src_w, src_h = img.size

    # Derive pixel dimensions preserving the longest axis
    if src_w / src_h >= target_w / target_h:
        # source is wider — constrain by height
        crop_h = src_h
        crop_w = int(src_h * target_w / target_h)
    else:
        # source is taller — constrain by width
        crop_w = src_w
        crop_h = int(src_w * target_h / target_w)

    sc = smartcrop.SmartCrop()
    result = sc.crop(img, crop_w, crop_h)

    top_crop = result["top_crop"]
    box = {
        "x": top_crop["x"],
        "y": top_crop["y"],
        "width": top_crop["width"],
        "height": top_crop["height"],
    }
    raw_score = top_crop.get("score", 1.0)
    score: float = raw_score.get("total", 1.0) if isinstance(raw_score, dict) else float(raw_score)

    cropped = img.crop((box["x"], box["y"], box["x"] + box["width"], box["y"] + box["height"]))
    buf = io.BytesIO()
    cropped.save(buf, format="JPEG", quality=92)
    return buf.getvalue(), box, score


def needs_fallback(score: float) -> bool:
    return score < _FALLBACK_THRESHOLD
