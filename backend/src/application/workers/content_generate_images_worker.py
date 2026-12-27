"""Worker assíncrono — gera as imagens de um conteúdo (single ou carrossel) via fallback multi-provider."""

from __future__ import annotations

import datetime as dt
import logging
import uuid
from typing import Any

import httpx

from src.application.contracts.worker_handler import WorkerHandler
from src.application.services.quota import increment_usage
from src.application.services.schedule_creation import (
    ScheduleCreationError,
    create_pending_schedule,
)
from src.infra.database.models.legacy.content import (
    Content,
    ContentImage,
    ContentStatus,
)
from src.infra.database.models.legacy.organization import OnboardingProfile, Workspace
from src.infra.database.session import session_scope
from src.infra.gateways.image.base import ReferenceImage
from src.infra.gateways.image.factory import get_image_provider
from src.infra.gateways.image.fallback_provider import AllImageProvidersFailedError
from src.infra.gateways.storage.s3_image_uploader import upload_image
from src.kernel.di.injectable import injectable

logger = logging.getLogger(__name__)

_image_providers: dict[str | None, object] = {}


def _get_image_provider(image_model: str | None = None):
    # Cacheado por image_model_id (None = default) — um override manual não
    # pode vazar para invocações warm seguintes que não pediram override.
    if image_model not in _image_providers:
        _image_providers[image_model] = get_image_provider(image_model)
    return _image_providers[image_model]


def _download_reference(url: str, label: str, workspace_id: uuid.UUID) -> ReferenceImage | None:
    try:
        with httpx.Client(timeout=30) as client:
            response = client.get(url)
            response.raise_for_status()
            mime = response.headers.get("content-type", "image/png")
            return ReferenceImage(data=response.content, mime=mime, label=label)
    except Exception:
        logger.exception(
            "Failed to download %s reference image for workspace_id=%s; "
            "continuing without it",
            label,
            workspace_id,
        )
        return None


def _load_references(session, workspace_id: uuid.UUID) -> list[ReferenceImage]:
    profile = (
        session.query(OnboardingProfile)
        .filter(OnboardingProfile.workspace_id == workspace_id)
        .first()
    )
    workspace = session.query(Workspace).filter(Workspace.id == workspace_id).first()

    references: list[ReferenceImage] = []

    if profile and profile.anchor_status == "done" and profile.anchor_image_url:
        anchor = _download_reference(profile.anchor_image_url, "brand visual anchor", workspace_id)
        if anchor:
            references.append(anchor)

    if workspace and workspace.logo_url:
        logo = _download_reference(workspace.logo_url, "real brand logo", workspace_id)
        if logo:
            references.append(logo)

    return references


@injectable
class ContentGenerateImagesWorkerHandler(WorkerHandler):
    def handle(self, payload: dict[str, Any]) -> None:
        content_id = uuid.UUID(payload["content_id"])
        workspace_id = uuid.UUID(payload["workspace_id"])
        debit_quota: bool = bool(payload.get("debit_quota", False))
        slides: list[dict] | None = payload.get("slides")
        auto_schedule: dict | None = payload.get("auto_schedule")
        image_model: str | None = payload.get("image_model")

        with session_scope() as session:
            if session.query(Content).filter(Content.id == content_id).first() is None:
                logger.error("Content not found for content_id=%s", content_id)
                return
            references = _load_references(session, workspace_id)

        try:
            if slides is not None:
                self._generate_carousel_images(content_id, workspace_id, slides, references, image_model)
            else:
                image_prompt: str = payload["image_prompt"]
                n: int = int(payload.get("n", 4))
                images = _get_image_provider(image_model).generate_batch(
                    image_prompt, n, references=references
                )
                self._save_single_images(content_id, workspace_id, image_prompt, images)
        except AllImageProvidersFailedError as exc:
            logger.error("All image providers failed for content_id=%s: %s", content_id, exc)
            self._mark_failed(content_id)
            return
        except Exception:
            logger.exception("Unexpected error generating images for content_id=%s", content_id)
            self._mark_failed(content_id)
            return

        try:
            with session_scope() as session:
                content = session.query(Content).filter(Content.id == content_id).first()
                if not content:
                    logger.error("Content not found for content_id=%s", content_id)
                    return

                content.status = ContentStatus.draft

                if debit_quota:
                    workspace = session.query(Workspace).filter(Workspace.id == workspace_id).first()
                    if workspace:
                        # Carrossel debita 1 unidade por slide gerado (cada slide é
                        # uma imagem independente); single debita 1 unidade fixa.
                        units = len(slides) if slides is not None else 1
                        increment_usage(session, workspace.organization_id, by=units)

                if auto_schedule:
                    self._try_auto_schedule(session, content, workspace_id, auto_schedule)

        except Exception:
            logger.exception("Failed to finalize content_id=%s", content_id)
            self._mark_failed(content_id)

    def _try_auto_schedule(self, session, content: Content, workspace_id: uuid.UUID, auto_schedule: dict) -> None:
        platforms: list[str] = auto_schedule.get("platforms") or []
        planned_date = auto_schedule.get("planned_date")
        publish_hour = int(auto_schedule.get("publish_hour", 9))
        if not platforms or not planned_date:
            return

        date_part = dt.date.fromisoformat(planned_date)
        scheduled_at = dt.datetime.combine(date_part, dt.time(hour=publish_hour), tzinfo=dt.UTC)

        last_detail = ""
        for platform in platforms:
            try:
                create_pending_schedule(session, content, workspace_id, platform, scheduled_at)
                return
            except ScheduleCreationError as exc:
                last_detail = exc.detail
                continue
            except Exception:
                logger.exception("Unexpected error auto-scheduling content_id=%s", content.id)
                return

        logger.warning(
            "Skipping auto-schedule for content_id=%s: no eligible platform (%s)",
            content.id,
            last_detail,
        )

    def _save_single_images(
        self, content_id: uuid.UUID, workspace_id: uuid.UUID, image_prompt: str, images: list
    ) -> None:
        with session_scope() as session:
            for i, generated in enumerate(images):
                image_id = uuid.uuid4()
                url = upload_image(
                    data=generated.data,
                    workspace_id=workspace_id,
                    content_id=content_id,
                    image_id=image_id,
                    mime=generated.mime,
                )
                session.add(
                    ContentImage(
                        id=image_id,
                        content_id=content_id,
                        image_url=url,
                        generation_prompt=image_prompt,
                        model=generated.model,
                        selected=i == 0,
                    )
                )

    def _generate_carousel_images(
        self,
        content_id: uuid.UUID,
        workspace_id: uuid.UUID,
        slides: list[dict],
        references: list[ReferenceImage] | None = None,
        image_model: str | None = None,
    ) -> None:
        provider = _get_image_provider(image_model)

        with session_scope() as session:
            existing_indexes = {
                index
                for (index,) in session.query(ContentImage.slide_index).filter(
                    ContentImage.content_id == content_id
                )
            }

        for slide in sorted(slides, key=lambda s: s.get("slide_index", 0)):
            image_prompt = slide["image_prompt"]
            slide_index = slide.get("slide_index", 0)
            overlay_text = slide.get("overlay_text")

            if slide_index in existing_indexes:
                continue

            generated_images = provider.generate_batch(image_prompt, 1, references=references)
            if not generated_images:
                continue
            generated = generated_images[0]

            with session_scope() as session:
                image_id = uuid.uuid4()
                url = upload_image(
                    data=generated.data,
                    workspace_id=workspace_id,
                    content_id=content_id,
                    image_id=image_id,
                    mime=generated.mime,
                )
                session.add(
                    ContentImage(
                        id=image_id,
                        content_id=content_id,
                        image_url=url,
                        generation_prompt=image_prompt,
                        model=generated.model,
                        selected=slide_index == 0,
                        slide_index=slide_index,
                        slide_text=overlay_text,
                    )
                )

    def _mark_failed(self, content_id: uuid.UUID) -> None:
        try:
            with session_scope() as session:
                content = session.query(Content).filter(Content.id == content_id).first()
                if content:
                    content.status = ContentStatus.failed
        except Exception:
            logger.exception("Failed to mark content_id=%s as failed", content_id)
