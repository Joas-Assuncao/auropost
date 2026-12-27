"""Worker assíncrono — publica o conteúdo agendado no LinkedIn."""

from __future__ import annotations

import asyncio
import logging
import uuid
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import and_, update

from src.application.contracts.worker_handler import WorkerHandler
from src.infra.database.models.legacy.content import (
    ContentImage,
    ContentPublication,
    PublicationStatus,
)
from src.infra.database.models.legacy.social import SocialAccount
from src.infra.database.session import session_scope
from src.infra.gateways.crypto.token_cipher import TokenCipherError, decrypt
from src.infra.gateways.social.linkedin_publisher import (
    LinkedInPublishError,
    publish_image,
)
from src.infra.gateways.social.publish_notifications import notify_publication_failed
from src.kernel.di.injectable import injectable

logging.getLogger().setLevel(logging.INFO)
logger = logging.getLogger(__name__)


@injectable
class ContentPublishLinkedinWorkerHandler(WorkerHandler):
    def handle(self, payload: dict[str, Any]) -> None:
        publication_id = uuid.UUID(payload["publication_id"])
        logger.info("linkedin worker triggered for publication_id=%s", publication_id)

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

            if social_account is None:
                logger.error("publication %s has no social_account linked", publication_id)
                publication.status = PublicationStatus.failed
                session.flush()
                notify_publication_failed(publication_id, "conta social não vinculada")
                return

            if social_account.token_expires_at is not None and social_account.token_expires_at < datetime.now(UTC):
                logger.error(
                    "social_account %s token expired at %s",
                    social_account.id,
                    social_account.token_expires_at,
                )
                publication.status = PublicationStatus.failed
                session.flush()
                notify_publication_failed(publication_id, "token de acesso expirado — reconecte a conta")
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
                logger.error("content %s has no selected image", content.id)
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

            author_urn = f"urn:li:person:{social_account.external_id}"
            image_url = selected_image.image_url
            caption = content.caption

            session.flush()

        logger.info(
            "calling linkedin publish_image for publication=%s author=%s image=%s",
            publication_id, author_urn, image_url,
        )
        try:
            external_post_id = asyncio.run(
                publish_image(author_urn, access_token, image_url, caption)
            )
        except LinkedInPublishError as exc:
            logger.exception("linkedin publish failed for publication %s", publication_id)
            self._mark_failed(publication_id, str(exc) or "erro na publicação do LinkedIn")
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

        logger.info("published content %s to linkedin as post %s", publication_id, external_post_id)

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
