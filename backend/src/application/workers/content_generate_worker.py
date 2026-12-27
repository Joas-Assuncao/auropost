"""Worker assíncrono — gera o texto/copy de um conteúdo (single, carrossel, blog, e-mail, roteiro)."""

from __future__ import annotations

import logging
import os
import uuid
from collections.abc import Callable
from typing import Any

from src.application.contracts.worker_handler import WorkerHandler
from src.application.errors.error_code import ErrorCode
from src.application.services.content.email_template import (
    render_email_html,
    render_email_markdown,
)
from src.application.services.content.generation import (
    load_generation_context,
    parse_ai_response,
)
from src.application.services.content.seo import analyze_seo, estimate_reading_time
from src.application.services.content.video_script import render_script_markdown
from src.infra.database.models.legacy.content import Content, ContentStatus, ContentType
from src.infra.database.session import session_scope
from src.infra.gateways.ai.base import AIProvider
from src.infra.gateways.ai.embeddings import generate_embedding
from src.infra.gateways.ai.factory import get_ai_provider
from src.infra.gateways.ai.prompts import (
    BLOG_ARTICLE_SYSTEM,
    CAROUSEL_GENERATION_SYSTEM,
    CONTENT_GENERATION_SYSTEM,
    EMAIL_CAMPAIGN_SYSTEM,
    VIDEO_SCRIPT_SYSTEM,
    assemble_image_prompt,
    build_blog_article_prompt,
    build_carousel_prompt,
    build_content_prompt,
    build_email_campaign_prompt,
    build_video_script_prompt,
)
from src.infra.gateways.jobs.base import WorkerKey
from src.kernel.di.injectable import injectable

# re-exportado para compatibilidade com callers/testes existentes
_parse_ai_response = parse_ai_response

logger = logging.getLogger(__name__)

_provider: AIProvider | None = None


def _get_provider() -> AIProvider:
    global _provider
    if _provider is None:
        _provider = get_ai_provider()
    return _provider


@injectable
class ContentGenerateWorkerHandler(WorkerHandler):
    def handle(self, payload: dict[str, Any]) -> None:
        content_id = uuid.UUID(payload["content_id"])
        workspace_id = uuid.UUID(payload["workspace_id"])
        content_type: str = payload.get("content_type", ContentType.single)

        handler_fn = self._handlers().get(content_type)
        if handler_fn is None:
            logger.error("Unknown content_type=%s for content_id=%s", content_type, content_id)
            self._mark_failed(content_id, ErrorCode.GENERATION_UNKNOWN_FORMAT)
            return

        handler_fn(content_id, workspace_id, payload)

    def _handlers(self) -> dict[str, Callable[[uuid.UUID, uuid.UUID, dict], None]]:
        return {
            ContentType.single: self._handle_single,
            ContentType.carousel: self._handle_carousel_event,
            ContentType.blog_article: self._handle_blog_article,
            ContentType.email_campaign: self._handle_email_campaign,
            ContentType.video_script: self._handle_video_script,
        }

    def _dispatch_image_worker(
        self,
        content_id: str,
        workspace_id: str,
        debit_quota: bool = False,
        image_prompt: str = "",
        slides: list[dict] | None = None,
        image_model: str | None = None,
    ) -> None:
        payload: dict = {
            "content_id": content_id,
            "workspace_id": workspace_id,
            "debit_quota": debit_quota,
        }
        if slides is not None:
            payload["slides"] = slides
        else:
            payload["image_prompt"] = image_prompt
            payload["n"] = int(os.environ.get("IMAGE_BATCH_SIZE", "2"))
        if image_model:
            payload["image_model"] = image_model

        from src.infra.gateways.jobs.factory import (
            get_worker_dispatcher,  # noqa: PLC0415
        )

        get_worker_dispatcher().dispatch(WorkerKey.content_generate_images, payload)

    def _mark_failed(self, content_id: uuid.UUID, failure_code: ErrorCode = ErrorCode.GENERATION_INTERNAL) -> None:
        try:
            with session_scope() as session:
                content = session.query(Content).filter(Content.id == content_id).first()
                if content:
                    content.status = ContentStatus.failed
                    content.failure_code = failure_code.value
        except Exception:
            logger.exception("Failed to mark content_id=%s as failed", content_id)

    def _handle_single(self, content_id: uuid.UUID, workspace_id: uuid.UUID, payload: dict) -> None:
        topic: str = payload["topic"]
        debit_quota: bool = bool(payload.get("debit_quota", False))
        image_model: str | None = payload.get("image_model")

        image_prompt = ""

        try:
            with session_scope() as session:
                provider = _get_provider()
                ctx = load_generation_context(session, workspace_id, content_id, provider)
                if ctx is None:
                    return

                profile = ctx.profile
                content = ctx.content

                user_prompt = build_content_prompt(
                    topic=topic,
                    industry=ctx.workspace.industry,
                    positioning=ctx.effective_positioning,
                    voice_tones=profile.voice_tones,
                    visual_style=profile.visual_style or "",
                    approved_vocabulary=profile.approved_vocabulary,
                    forbidden_terms=profile.forbidden_terms,
                    visual_preference=getattr(profile, "visual_preference", "auto") or "auto",
                    recent_history=ctx.recent_history,
                    anchor_description=ctx.anchor_description,
                    logo_description=ctx.logo_description,
                    visual_identity=profile.visual_identity or "",
                    performance=ctx.performance,
                )

                parsed: dict | None = None

                required_keys = ("concept", "title", "caption", "scene_description", "design_direction", "visual_format")

                for attempt in range(2):
                    raw = provider.generate_content(CONTENT_GENERATION_SYSTEM, user_prompt)
                    parsed = parse_ai_response(raw)
                    if parsed and all(k in parsed for k in required_keys):
                        break
                    # Fallback: accept legacy image_subject format during transition
                    if parsed and "image_subject" in parsed and "title" in parsed and "caption" in parsed:
                        parsed.setdefault("scene_description", parsed["image_subject"])
                        parsed.setdefault("design_direction", "")
                        parsed.setdefault("visual_format", "editorial_photo")
                        parsed.setdefault("overlay_text", None)
                        break
                    logger.warning("Parse attempt %d failed for content_id=%s", attempt + 1, content_id)

                if parsed and all(k in parsed for k in required_keys):
                    logger.info(
                        "Generated concept for content_id=%s: %s",
                        content_id,
                        parsed.get("concept", "")[:200],
                    )
                    content.title = parsed["title"]
                    content.caption = parsed["caption"]
                    content.concept = parsed.get("concept", "")
                    content.visual_format = parsed.get("visual_format", "editorial_photo")

                    scene_description = parsed.get("scene_description", "")
                    design_direction = parsed.get("design_direction", "")
                    visual_format = parsed.get("visual_format", "editorial_photo")
                    overlay_text = parsed.get("overlay_text") or None

                    image_prompt = (
                        assemble_image_prompt(
                            scene_description=scene_description,
                            design_direction=design_direction,
                            visual_format=visual_format,
                            overlay_text=overlay_text,
                            visual_identity=profile.visual_identity,
                            anchor_description=ctx.anchor_description,
                            logo_description=ctx.logo_description,
                            color_palette=profile.color_palette,
                            has_logo_reference=bool(ctx.workspace.logo_url),
                        )
                        if scene_description
                        else ""
                    )

                    concept_text = f"{parsed.get('concept', '')}\n{scene_description}".strip()
                    embedding = generate_embedding(concept_text)
                    if embedding:
                        content.concept_embedding = embedding

                    if image_prompt:
                        content.generation_payload = {
                            "image_prompt": image_prompt,
                            "n": int(os.environ.get("IMAGE_BATCH_SIZE", "2")),
                            "image_model": image_model,
                        }
                    else:
                        content.status = ContentStatus.draft
                else:
                    logger.error("All parse attempts failed for content_id=%s", content_id)
                    content.status = ContentStatus.failed
                    content.failure_code = ErrorCode.GENERATION_AI_PARSE_FAILED.value
                    return

            if image_prompt:
                self._dispatch_image_worker(
                    str(content_id),
                    str(workspace_id),
                    debit_quota,
                    image_prompt=image_prompt,
                    image_model=image_model,
                )

        except Exception:
            logger.exception("Unhandled error generating content_id=%s", content_id)
            self._mark_failed(content_id, ErrorCode.GENERATION_INTERNAL)

    def _handle_carousel_event(self, content_id: uuid.UUID, workspace_id: uuid.UUID, payload: dict) -> None:
        topic: str = payload["topic"]
        debit_quota: bool = bool(payload.get("debit_quota", False))
        slide_count: int | None = payload.get("slide_count")
        with_text: bool = bool(payload.get("with_text", True))
        image_model: str | None = payload.get("image_model")
        self._handle_carousel(
            content_id, workspace_id, topic, slide_count or 5, with_text, debit_quota, image_model
        )

    def _handle_carousel(
        self,
        content_id: uuid.UUID,
        workspace_id: uuid.UUID,
        topic: str,
        slide_count: int,
        with_text: bool,
        debit_quota: bool,
        image_model: str | None = None,
    ) -> None:
        slides: list[dict] = []

        try:
            with session_scope() as session:
                provider = _get_provider()
                ctx = load_generation_context(session, workspace_id, content_id, provider)
                if ctx is None:
                    return

                profile = ctx.profile
                content = ctx.content

                user_prompt = build_carousel_prompt(
                    topic=topic,
                    industry=ctx.workspace.industry,
                    slide_count=slide_count,
                    with_text=with_text,
                    positioning=ctx.effective_positioning,
                    voice_tones=profile.voice_tones,
                    visual_style=profile.visual_style or "",
                    approved_vocabulary=profile.approved_vocabulary,
                    forbidden_terms=profile.forbidden_terms,
                    recent_history=ctx.recent_history,
                    anchor_description=ctx.anchor_description,
                    logo_description=ctx.logo_description,
                    visual_identity=profile.visual_identity or "",
                    performance=ctx.performance,
                )

                parsed: dict | None = None
                required_keys = ("concept", "title", "caption", "slides")

                for attempt in range(2):
                    raw = provider.generate_content(CAROUSEL_GENERATION_SYSTEM, user_prompt, max_tokens=4096)
                    parsed = parse_ai_response(raw)
                    if parsed and all(k in parsed for k in required_keys) and isinstance(parsed["slides"], list):
                        break
                    logger.warning("Carousel parse attempt %d failed for content_id=%s", attempt + 1, content_id)

                if not (parsed and all(k in parsed for k in required_keys) and parsed["slides"]):
                    logger.error("All carousel parse attempts failed for content_id=%s", content_id)
                    content.status = ContentStatus.failed
                    content.failure_code = ErrorCode.GENERATION_AI_PARSE_FAILED.value
                    return

                logger.info(
                    "Generated carousel concept for content_id=%s: %s",
                    content_id,
                    parsed.get("concept", "")[:200],
                )
                content.title = parsed["title"]
                content.caption = parsed["caption"]
                content.concept = parsed.get("concept", "")
                content.visual_format = "mixed_media" if with_text else "editorial_photo"

                visual_format = content.visual_format
                scene_texts = []
                for raw_slide in sorted(parsed["slides"], key=lambda s: s.get("slide_index", 0))[:slide_count]:
                    scene_description = raw_slide.get("scene_description", "")
                    design_direction = raw_slide.get("design_direction", "")
                    overlay_text = raw_slide.get("overlay_text") if with_text else None
                    scene_texts.append(scene_description)

                    if not scene_description:
                        continue

                    image_prompt = assemble_image_prompt(
                        scene_description=scene_description,
                        design_direction=design_direction,
                        visual_format=visual_format,
                        overlay_text=overlay_text,
                        visual_identity=profile.visual_identity,
                        anchor_description=ctx.anchor_description,
                        logo_description=ctx.logo_description,
                        color_palette=profile.color_palette,
                        has_logo_reference=bool(ctx.workspace.logo_url),
                    )
                    slides.append(
                        {
                            "slide_index": raw_slide.get("slide_index", len(slides)),
                            "image_prompt": image_prompt,
                            "overlay_text": overlay_text,
                        }
                    )

                concept_text = f"{parsed.get('concept', '')}\n" + "\n".join(scene_texts)
                embedding = generate_embedding(concept_text.strip())
                if embedding:
                    content.concept_embedding = embedding

                if slides:
                    content.generation_payload = {"slides": slides, "image_model": image_model}
                else:
                    content.status = ContentStatus.draft

            if slides:
                self._dispatch_image_worker(
                    str(content_id),
                    str(workspace_id),
                    debit_quota,
                    slides=slides,
                    image_model=image_model,
                )

        except Exception:
            logger.exception("Unhandled error generating carousel content_id=%s", content_id)
            self._mark_failed(content_id, ErrorCode.GENERATION_INTERNAL)

    def _handle_blog_article(self, content_id: uuid.UUID, workspace_id: uuid.UUID, payload: dict) -> None:
        topic: str = payload["topic"]
        target_keywords: list[str] = payload.get("target_keywords") or []
        word_count: int = int(payload.get("word_count") or 1200)

        try:
            with session_scope() as session:
                provider = _get_provider()
                ctx = load_generation_context(session, workspace_id, content_id, provider)
                if ctx is None:
                    return

                profile = ctx.profile
                content = ctx.content

                user_prompt = build_blog_article_prompt(
                    topic=topic,
                    industry=ctx.workspace.industry,
                    positioning=ctx.effective_positioning,
                    voice_tones=profile.voice_tones,
                    approved_vocabulary=profile.approved_vocabulary,
                    forbidden_terms=profile.forbidden_terms,
                    recent_history=ctx.recent_history,
                    target_keywords=target_keywords,
                    word_count=word_count,
                )

                parsed: dict | None = None
                required_keys = ("title", "slug", "meta_description", "excerpt", "keywords", "outline", "body_markdown")

                for attempt in range(2):
                    raw = provider.generate_content(BLOG_ARTICLE_SYSTEM, user_prompt, max_tokens=4096)
                    parsed = parse_ai_response(raw)
                    if parsed and all(k in parsed for k in required_keys):
                        break
                    logger.warning("Blog article parse attempt %d failed for content_id=%s", attempt + 1, content_id)

                if not (parsed and all(k in parsed for k in required_keys)):
                    logger.error("All blog article parse attempts failed for content_id=%s", content_id)
                    content.status = ContentStatus.failed
                    content.failure_code = ErrorCode.GENERATION_AI_PARSE_FAILED.value
                    return

                body_markdown = parsed["body_markdown"]
                keywords = parsed.get("keywords") or target_keywords
                reading_time = parsed.get("reading_time_min") or estimate_reading_time(body_markdown)
                seo_report = analyze_seo(
                    title=parsed["title"],
                    meta_description=parsed["meta_description"],
                    body_markdown=body_markdown,
                    keywords=keywords,
                )

                content.title = parsed["title"]
                content.caption = parsed["excerpt"]
                content.body = body_markdown
                content.doc_metadata = {
                    "slug": parsed["slug"],
                    "meta_description": parsed["meta_description"],
                    "excerpt": parsed["excerpt"],
                    "keywords": keywords,
                    "outline": parsed["outline"],
                    "reading_time_min": reading_time,
                    "seo": {
                        "score": seo_report.score,
                        "issues": [
                            {"severity": i.severity, "code": i.code, "message": i.message}
                            for i in seo_report.issues
                        ],
                    },
                }

                embedding = generate_embedding(f"{parsed['title']}\n{parsed['excerpt']}".strip())
                if embedding:
                    content.concept_embedding = embedding

                content.status = ContentStatus.draft

        except Exception:
            logger.exception("Unhandled error generating blog article content_id=%s", content_id)
            self._mark_failed(content_id, ErrorCode.GENERATION_INTERNAL)

    def _handle_email_campaign(self, content_id: uuid.UUID, workspace_id: uuid.UUID, payload: dict) -> None:
        topic: str = payload["topic"]
        objective: str = payload.get("objective") or "newsletter"
        include_hero_image: bool = bool(payload.get("include_hero_image", False))
        debit_quota: bool = bool(payload.get("debit_quota", False))
        image_model: str | None = payload.get("image_model")

        image_prompt = ""

        try:
            with session_scope() as session:
                provider = _get_provider()
                ctx = load_generation_context(session, workspace_id, content_id, provider)
                if ctx is None:
                    return

                profile = ctx.profile
                workspace = ctx.workspace
                content = ctx.content

                user_prompt = build_email_campaign_prompt(
                    topic=topic,
                    industry=workspace.industry,
                    objective=objective,
                    positioning=ctx.effective_positioning,
                    voice_tones=profile.voice_tones,
                    approved_vocabulary=profile.approved_vocabulary,
                    forbidden_terms=profile.forbidden_terms,
                    recent_history=ctx.recent_history,
                )

                parsed: dict | None = None
                required_keys = ("subject", "subject_variants", "preheader", "blocks", "cta", "plain_text")

                for attempt in range(2):
                    raw = provider.generate_content(EMAIL_CAMPAIGN_SYSTEM, user_prompt, max_tokens=2048)
                    parsed = parse_ai_response(raw)
                    if parsed and all(k in parsed for k in required_keys) and isinstance(parsed["blocks"], list):
                        break
                    logger.warning("Email campaign parse attempt %d failed for content_id=%s", attempt + 1, content_id)

                if not (parsed and all(k in parsed for k in required_keys) and isinstance(parsed["blocks"], list)):
                    logger.error("All email campaign parse attempts failed for content_id=%s", content_id)
                    content.status = ContentStatus.failed
                    content.failure_code = ErrorCode.GENERATION_AI_PARSE_FAILED.value
                    return

                subject = parsed["subject"]
                preheader = parsed["preheader"]
                blocks = parsed["blocks"]
                cta = parsed.get("cta")

                primary_color = (profile.color_palette or [None])[0]
                html_body = render_email_html(
                    brand_name=workspace.name,
                    primary_color=primary_color,
                    subject=subject,
                    preheader=preheader,
                    blocks=blocks,
                    cta=cta,
                )

                content.title = subject
                content.caption = preheader
                content.body = render_email_markdown(subject, preheader, blocks, cta)
                content.doc_metadata = {
                    "subject": subject,
                    "subject_variants": parsed["subject_variants"],
                    "preheader": preheader,
                    "blocks": blocks,
                    "cta": cta,
                    "plain_text": parsed["plain_text"],
                    "objective": objective,
                    "html": html_body,
                }

                embedding = generate_embedding(f"{subject}\n{preheader}".strip())
                if embedding:
                    content.concept_embedding = embedding

                if include_hero_image:
                    image_prompt = assemble_image_prompt(
                        scene_description=f"Hero image for an email campaign about: {topic}",
                        design_direction="Clean, on-brand editorial photo suitable for an email header, no text overlay.",
                        visual_format="editorial_photo",
                        overlay_text=None,
                        visual_identity=profile.visual_identity,
                        anchor_description=ctx.anchor_description,
                        logo_description=ctx.logo_description,
                        color_palette=profile.color_palette,
                        has_logo_reference=bool(ctx.workspace.logo_url),
                    )
                    content.generation_payload = {
                        "image_prompt": image_prompt,
                        "n": 1,
                        "image_model": image_model,
                    }
                else:
                    content.status = ContentStatus.draft

            if image_prompt:
                self._dispatch_image_worker(
                    str(content_id),
                    str(workspace_id),
                    debit_quota,
                    image_prompt=image_prompt,
                    image_model=image_model,
                )

        except Exception:
            logger.exception("Unhandled error generating email campaign content_id=%s", content_id)
            self._mark_failed(content_id, ErrorCode.GENERATION_INTERNAL)

    def _handle_video_script(self, content_id: uuid.UUID, workspace_id: uuid.UUID, payload: dict) -> None:
        topic: str = payload["topic"]
        duration_s: int = int(payload.get("duration_s") or 30)
        storyboard: bool = bool(payload.get("storyboard", False))
        debit_quota: bool = bool(payload.get("debit_quota", False))
        image_model: str | None = payload.get("image_model")

        slides: list[dict] = []

        try:
            with session_scope() as session:
                provider = _get_provider()
                ctx = load_generation_context(session, workspace_id, content_id, provider)
                if ctx is None:
                    return

                profile = ctx.profile
                content = ctx.content

                user_prompt = build_video_script_prompt(
                    topic=topic,
                    industry=ctx.workspace.industry,
                    duration_s=duration_s,
                    positioning=ctx.effective_positioning,
                    voice_tones=profile.voice_tones,
                    approved_vocabulary=profile.approved_vocabulary,
                    forbidden_terms=profile.forbidden_terms,
                    recent_history=ctx.recent_history,
                )

                parsed: dict | None = None
                required_keys = (
                    "hook", "concept", "duration_s", "beats", "cta", "caption", "hashtags", "audio_suggestion",
                )

                for attempt in range(2):
                    raw = provider.generate_content(VIDEO_SCRIPT_SYSTEM, user_prompt, max_tokens=4096)
                    parsed = parse_ai_response(raw)
                    if parsed and all(k in parsed for k in required_keys) and isinstance(parsed["beats"], list):
                        break
                    logger.warning("Video script parse attempt %d failed for content_id=%s", attempt + 1, content_id)

                if not (parsed and all(k in parsed for k in required_keys) and parsed["beats"]):
                    logger.error("All video script parse attempts failed for content_id=%s", content_id)
                    content.status = ContentStatus.failed
                    content.failure_code = ErrorCode.GENERATION_AI_PARSE_FAILED.value
                    return

                hook = parsed["hook"]
                concept = parsed["concept"]
                beats = sorted(parsed["beats"], key=lambda b: b.get("index", 0))
                cta = parsed.get("cta")
                caption = parsed["caption"]
                hashtags = parsed.get("hashtags") or []
                audio_suggestion = parsed.get("audio_suggestion") or ""

                content.title = hook
                content.caption = caption
                content.body = render_script_markdown(
                    hook=hook,
                    concept=concept,
                    duration_s=duration_s,
                    beats=beats,
                    cta=cta,
                    caption=caption,
                    hashtags=hashtags,
                    audio_suggestion=audio_suggestion,
                )
                content.doc_metadata = {
                    "hook": hook,
                    "concept": concept,
                    "duration_s": duration_s,
                    "beats": beats,
                    "cta": cta,
                    "hashtags": hashtags,
                    "audio_suggestion": audio_suggestion,
                }

                embedding = generate_embedding(f"{hook}\n{concept}".strip())
                if embedding:
                    content.concept_embedding = embedding

                if storyboard:
                    for beat in beats:
                        scene_description = beat.get("shot_direction", "")
                        if not scene_description:
                            continue
                        b_roll = beat.get("b_roll", "")
                        if b_roll:
                            scene_description = f"{scene_description}. {b_roll}"
                        image_prompt = assemble_image_prompt(
                            scene_description=scene_description,
                            design_direction="",
                            visual_format="editorial_photo",
                            overlay_text=beat.get("on_screen_text") or None,
                            visual_identity=profile.visual_identity,
                            anchor_description=ctx.anchor_description,
                            logo_description=ctx.logo_description,
                            color_palette=profile.color_palette,
                            has_logo_reference=bool(ctx.workspace.logo_url),
                        )
                        slides.append(
                            {
                                "slide_index": beat.get("index", len(slides)),
                                "image_prompt": image_prompt,
                                "overlay_text": beat.get("on_screen_text"),
                            }
                        )

                if slides:
                    content.generation_payload = {"slides": slides, "image_model": image_model}
                else:
                    content.status = ContentStatus.draft

            if slides:
                self._dispatch_image_worker(
                    str(content_id),
                    str(workspace_id),
                    debit_quota,
                    slides=slides,
                    image_model=image_model,
                )

        except Exception:
            logger.exception("Unhandled error generating video script content_id=%s", content_id)
            self._mark_failed(content_id, ErrorCode.GENERATION_INTERNAL)
