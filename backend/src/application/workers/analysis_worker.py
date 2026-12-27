"""Worker assíncrono — roda a análise de marca via IA (voz, estilo visual, positioning, scraping do site)."""

from __future__ import annotations

import io
import json
import logging
import re
import uuid
from typing import Any

from PIL import Image, UnidentifiedImageError

from src.application.contracts.worker_handler import WorkerHandler
from src.infra.database.models.legacy.organization import OnboardingProfile, Workspace
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.infra.gateways.ai.factory import get_ai_provider
from src.infra.gateways.ai.prompts import (
    BRAND_ANALYSIS_SYSTEM,
    build_brand_analysis_prompt,
)
from src.infra.gateways.jobs.base import WorkerKey
from src.infra.gateways.webscrape.base import SiteSnapshot
from src.infra.gateways.webscrape.factory import get_site_scraper
from src.kernel.di.injectable import injectable
from src.shared.config.env import AWS_REGION, LOGO_BUCKET, LOGO_KEY_PREFIX

logger = logging.getLogger(__name__)

MIN_LOGO_DIMENSION = 64
HEX_COLOR_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")
_ALLOWED_LOGO_CONTENT_TYPES = {"image/png": "png", "image/jpeg": "jpg", "image/svg+xml": "svg"}
_MAX_LOGO_BYTES = 5 * 1024 * 1024  # 5 MB


def _parse_response(raw: str) -> dict | None:
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        pass

    match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", raw, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass

    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            pass

    return None


def _fetch_site_snapshot(site_url: str | None) -> SiteSnapshot | None:
    if not site_url:
        return None
    try:
        return get_site_scraper().fetch(site_url)
    except Exception:
        logger.exception("Site scraping failed for site_url=%s — continuing without it", site_url)
        return None


def _validate_logo_image(data: bytes, content_type: str) -> tuple[bytes, str] | None:
    try:
        image = Image.open(io.BytesIO(data))
        image.verify()
        image = Image.open(io.BytesIO(data))  # re-open: verify() leaves the image unusable
    except (UnidentifiedImageError, OSError):
        return None

    if image.width < MIN_LOGO_DIMENSION or image.height < MIN_LOGO_DIMENSION:
        return None

    if content_type in _ALLOWED_LOGO_CONTENT_TYPES:
        return data, content_type

    buffer = io.BytesIO()
    image.convert("RGBA").save(buffer, format="PNG")
    return buffer.getvalue(), "image/png"


def _dominant_colors_from_logo(data: bytes, max_colors: int = 3) -> list[str]:
    try:
        image = Image.open(io.BytesIO(data)).convert("RGB")
        image.thumbnail((128, 128))
        quantized = image.quantize(colors=8, method=Image.MEDIANCUT)
        palette = quantized.getpalette() or []
        color_counts = sorted(quantized.getcolors() or [], key=lambda c: c[0], reverse=True)
    except Exception:
        return []

    colors: list[str] = []
    for _, index in color_counts:
        r, g, b = palette[index * 3 : index * 3 + 3]
        max_c, min_c = max(r, g, b), min(r, g, b)
        luminance = (0.299 * r + 0.587 * g + 0.114 * b) / 255
        saturation = 0 if max_c == 0 else (max_c - min_c) / max_c
        if luminance < 0.08 or luminance > 0.94 or saturation < 0.12:
            continue
        colors.append(f"#{r:02X}{g:02X}{b:02X}")
        if len(colors) >= max_colors:
            break
    return colors


def upload_logo_bytes(workspace_id: str, data: bytes, content_type: str) -> str:
    """Upload logo bytes fetched from an external source (e.g. brand site) directly to S3.

    Returns the public logo URL. Raises ValueError if content_type/size is not allowed
    or the bucket is not configured.
    """
    if not LOGO_BUCKET:
        raise ValueError("LOGO_BUCKET is not configured")
    extension = _ALLOWED_LOGO_CONTENT_TYPES.get(content_type)
    if extension is None:
        raise ValueError(f"Content type {content_type!r} not allowed. Allowed: {set(_ALLOWED_LOGO_CONTENT_TYPES)}")
    if len(data) > _MAX_LOGO_BYTES:
        raise ValueError(f"Logo size {len(data)} exceeds max of {_MAX_LOGO_BYTES} bytes")

    key = f"{LOGO_KEY_PREFIX}{workspace_id}/{uuid.uuid4()}.{extension}"

    from src.infra.gateways.storage.s3_object_store import upload_bytes  # noqa: PLC0415

    upload_bytes(LOGO_BUCKET, key, data, content_type)
    return f"https://{LOGO_BUCKET}.s3.{AWS_REGION}.amazonaws.com/{key}"


def dispatch_logo_describe(workspace_id: str, logo_url: str) -> None:
    from src.infra.gateways.jobs.factory import (
        get_worker_dispatcher,  # noqa: PLC0415
    )

    get_worker_dispatcher().dispatch(WorkerKey.logo_describe, {"workspace_id": workspace_id, "logo_url": logo_url})


def _try_adopt_logo_from_site(
    workspace: Workspace,
    profile: OnboardingProfile,
    ai_fields: dict,
    snapshot: SiteSnapshot | None,
) -> list[str]:
    """Downloads/validates/uploads a logo detected on the site, if the workspace has none yet.

    Returns dominant colors extracted from the adopted logo, if any.
    """
    if not snapshot or not snapshot.logo_candidate_url or workspace.logo_url:
        return []

    try:
        scraper = get_site_scraper()
        fetched = scraper.fetch_binary(snapshot.logo_candidate_url)
        if not fetched:
            return []
        raw_bytes, content_type = fetched

        validated = _validate_logo_image(raw_bytes, content_type)
        if not validated:
            return []
        final_bytes, final_content_type = validated

        logo_url = upload_logo_bytes(str(workspace.id), final_bytes, final_content_type)
        workspace.logo_url = logo_url
        ai_fields["logo_url"] = True
        profile.logo_status = "processing"
        dispatch_logo_describe(str(workspace.id), logo_url)

        return _dominant_colors_from_logo(final_bytes)
    except Exception:
        logger.exception("Failed adopting logo from site for workspace_id=%s", workspace.id)
        return []


@injectable
class AnalysisWorkerHandler(WorkerHandler):
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow

    def handle(self, payload: dict[str, Any]) -> None:
        workspace_id = uuid.UUID(payload["workspace_id"])
        site_url: str | None = payload.get("site_url")
        instagram_url: str | None = payload.get("instagram_url")

        with self.uow as session:
            workspace = session.query(Workspace).filter(Workspace.id == workspace_id).first()
            profile = (
                session.query(OnboardingProfile)
                .filter(OnboardingProfile.workspace_id == workspace_id)
                .first()
            )
            if not workspace or not profile:
                logger.error("Missing workspace/profile for brand analysis: workspace_id=%s", workspace_id)
                return

            profile.analysis_status = "running"
            session.commit()

            try:
                snapshot = _fetch_site_snapshot(site_url)
                ai_fields = dict(profile.ai_generated_fields or {})

                logo_colors = _try_adopt_logo_from_site(workspace, profile, ai_fields, snapshot)
                detected_colors = list(dict.fromkeys(logo_colors + (snapshot.colors if snapshot else [])))[:3]

                site_text = None
                if snapshot:
                    site_text = " ".join(part for part in [snapshot.description, snapshot.text_excerpt] if part).strip() or None

                provider = get_ai_provider()
                prompt = build_brand_analysis_prompt(
                    industry=workspace.industry,
                    business_name=workspace.name,
                    site_url=site_url,
                    instagram_url=instagram_url,
                    site_title=snapshot.title if snapshot else None,
                    site_text=site_text,
                    detected_colors=detected_colors or None,
                    detected_fonts=snapshot.fonts if snapshot else None,
                )
                raw = provider.generate_content(BRAND_ANALYSIS_SYSTEM, prompt)
                parsed = _parse_response(raw)
                if not parsed:
                    raise ValueError("AI response could not be parsed as JSON")

                if parsed.get("voice_tones"):
                    profile.voice_tones = parsed["voice_tones"]
                    ai_fields["voice_tones"] = True
                if parsed.get("visual_style"):
                    profile.visual_style = parsed["visual_style"]
                    ai_fields["visual_style"] = True
                if parsed.get("positioning"):
                    profile.positioning = parsed["positioning"]
                    ai_fields["positioning"] = True
                if parsed.get("approved_vocabulary"):
                    profile.approved_vocabulary = parsed["approved_vocabulary"]
                    ai_fields["approved_vocabulary"] = True
                if parsed.get("forbidden_terms"):
                    profile.forbidden_terms = parsed["forbidden_terms"]
                    ai_fields["forbidden_terms"] = True

                if not profile.color_palette:
                    palette = [c for c in parsed.get("color_palette") or [] if HEX_COLOR_RE.match(c)][:3]
                    if palette:
                        profile.color_palette = palette
                        ai_fields["color_palette"] = True

                if not profile.business_description and parsed.get("business_description"):
                    profile.business_description = parsed["business_description"]
                    ai_fields["business_description"] = True

                if not profile.products_services and parsed.get("products_services"):
                    profile.products_services = parsed["products_services"]
                    ai_fields["products_services"] = True

                profile.ai_generated_fields = ai_fields
                profile.analysis_status = "done"
                session.commit()
                logger.info("Brand analysis done for workspace_id=%s", workspace_id)
            except Exception:
                logger.exception("Brand analysis failed for workspace_id=%s", workspace_id)
                profile.analysis_status = "failed"
                session.commit()
