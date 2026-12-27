"""Worker assíncrono — publica o conteúdo agendado no Instagram (single ou carrossel)."""

from __future__ import annotations

import asyncio
import logging
import uuid
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import and_, update
from sqlalchemy.orm import Session

from src.application.contracts.worker_handler import WorkerHandler
from src.infra.database.models.legacy.content import (
    ContentImage,
    ContentImageVariant,
    ContentPublication,
    ContentType,
    PublicationStatus,
)
from src.infra.database.models.legacy.social import SocialAccount
from src.infra.database.session import session_scope
from src.infra.gateways.crypto.token_cipher import TokenCipherError, decrypt
from src.infra.gateways.social.instagram_publisher import (
    InstagramPublishError,
    publish_carousel,
    publish_image,
)
from src.infra.gateways.social.publish_notifications import notify_publication_failed
from src.kernel.di.injectable import injectable

logger = logging.getLogger(__name__)


@injectable
class ContentPublishInstagramWorkerHandler(WorkerHandler):
    def handle(self, payload: dict[str, Any]) -> None:
        publication_id = uuid.UUID(payload["publication_id"])

        with session_scope() as session:
            # Atomic claim: transition scheduled→publishing; skip if already claimed/canceled
            result = session.execute(
                update(ContentPublication)
                .where(
                    and_(
                        ContentPublication.id == publication_id,
                        ContentPublication.status == PublicationStatus.scheduled,
                    )
                )
                .values(status=PublicationStatus.publishing)
                .returning(ContentPublication.id)
                .execution_options(synchronize_session=False)
            )
            if result.fetchone() is None:
                logger.warning(
                    "publication %s not in 'scheduled' state, skipping (already claimed or canceled)",
                    publication_id,
                )
                return

            publication = (
                session.query(ContentPublication)
                .filter(ContentPublication.id == publication_id)
                .first()
            )

            if publication is None:
                logger.error("publication not found after claim: %s", publication_id)
                return

            content = publication.content
            social_account: SocialAccount | None = publication.social_account

            reason_no_account = None
            if social_account is None:
                logger.error("publication %s has no social_account linked", publication_id)
                publication.status = PublicationStatus.failed
                session.flush()
                reason_no_account = "conta social não vinculada"
            elif social_account.token_expires_at is not None and social_account.token_expires_at < datetime.now(UTC):
                logger.error(
                    "social_account %s token expired at %s",
                    social_account.id,
                    social_account.token_expires_at,
                )
                publication.status = PublicationStatus.failed
                session.flush()
                reason_no_account = "token de acesso expirado — reconecte a conta"

            if reason_no_account is not None:
                notify_publication_failed(publication_id, reason_no_account)
                return

            selected_image: ContentImage | None = (
                session.query(ContentImage)
                .filter(
                    ContentImage.content_id == content.id,
                    ContentImage.selected.is_(True),
                )
                .first()
            )

            if selected_image is None:
                # Fallback: use the first available image if none is explicitly selected
                selected_image = (
                    session.query(ContentImage)
                    .filter(ContentImage.content_id == content.id)
                    .first()
                )

            if selected_image is None:
                logger.error("content %s has no images", content.id)
                publication.status = PublicationStatus.failed
                session.flush()
                notify_publication_failed(publication_id, "conteúdo sem imagem")
                return

            try:
                access_token = decrypt(social_account.access_token)
            except TokenCipherError:
                logger.exception("failed to decrypt token for social_account %s", social_account.id)
                publication.status = PublicationStatus.failed
                session.flush()
                notify_publication_failed(publication_id, "falha ao descriptografar token — reconecte a conta")
                return

            ig_user_id = social_account.external_id
            caption = content.caption

            if content.content_type == ContentType.carousel:
                all_images: list[ContentImage] = (
                    session.query(ContentImage)
                    .filter(ContentImage.content_id == content.id)
                    .order_by(ContentImage.slide_index)
                    .all()
                )
                image_urls = [
                    self._resolve_instagram_url(session, img, content, publication_id)
                    for img in all_images
                ]
                session.flush()
                publish_coro = (
                    publish_carousel(ig_user_id, access_token, image_urls, caption)
                    if len(image_urls) >= 2
                    else publish_image(ig_user_id, access_token, image_urls[0], caption)
                )
            else:
                image_url = self._resolve_instagram_url(session, selected_image, content, publication_id)
                session.flush()
                publish_coro = publish_image(ig_user_id, access_token, image_url, caption)

        try:
            external_post_id = asyncio.run(publish_coro)
        except InstagramPublishError as exc:
            logger.exception("instagram publish failed for publication %s", publication_id)
            self._mark_failed(publication_id, str(exc) or "erro na publicação do Instagram")
            return
        except Exception as exc:
            logger.exception("unexpected error publishing publication %s", publication_id)
            self._mark_failed(publication_id, str(exc) or "erro inesperado na publicação")
            return

        with session_scope() as session:
            publication = (
                session.query(ContentPublication)
                .filter(ContentPublication.id == publication_id)
                .first()
            )
            if publication:
                publication.status = PublicationStatus.published
                publication.published_at = datetime.now(UTC)
                publication.external_post_id = external_post_id

        logger.info("published content %s to instagram as post %s", publication_id, external_post_id)

    def _resolve_instagram_url(
        self,
        session: Session,
        image: ContentImage,
        content,
        publication_id: uuid.UUID,
    ) -> str:
        variant: ContentImageVariant | None = (
            session.query(ContentImageVariant)
            .filter(
                ContentImageVariant.content_image_id == image.id,
                ContentImageVariant.platform == "instagram",
            )
            .first()
        )
        if variant is not None:
            return variant.image_url

        try:
            from src.infra.gateways.jobs.base import FunctionKey  # noqa: PLC0415
            from src.infra.gateways.jobs.factory import (
                get_function_invoker,  # noqa: PLC0415
            )

            adapter_result = get_function_invoker().invoke_sync(
                FunctionKey.image_adapter,
                {
                    "content_image_id": str(image.id),
                    "content_id": str(content.id),
                    "workspace_id": str(content.workspace_id),
                    "source_url": image.image_url,
                    "platform": "instagram",
                    "crop_box": None,
                },
            )
            session.add(
                ContentImageVariant(
                    id=uuid.uuid4(),
                    content_image_id=image.id,
                    platform="instagram",
                    image_url=adapter_result["image_url"],
                    method=adapter_result["method"],
                    crop_box=adapter_result.get("crop_box"),
                    model=adapter_result.get("model"),
                )
            )
            return adapter_result["image_url"]
        except Exception:
            logger.exception(
                "image_adapter failed for publication %s, using base image",
                publication_id,
            )

        return image.image_url

    def _mark_failed(self, publication_id: uuid.UUID, reason: str) -> None:
        try:
            with session_scope() as session:
                publication = (
                    session.query(ContentPublication)
                    .filter(ContentPublication.id == publication_id)
                    .first()
                )
                if publication:
                    publication.status = PublicationStatus.failed
        except Exception:
            logger.exception("failed to mark publication %s as failed", publication_id)
        notify_publication_failed(publication_id, reason)
