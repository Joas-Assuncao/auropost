"""ViewExternalLinkUseCase — preview público de conteúdo via magic link."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from datetime import UTC, datetime

from src.application.errors.application.gone import Gone
from src.application.errors.application.resource_not_found import ResourceNotFound
from src.infra.database.models.legacy.content import ApprovalEvent
from src.infra.database.repositories.external_link_repository import (
    ExternalLinkRepository,
)
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable


@dataclass
class ViewExternalLinkInput:
    token: str


@injectable
class ViewExternalLinkUseCase:
    def __init__(self, external_link_repository: ExternalLinkRepository, uow: UnitOfWork) -> None:
        self.repo = external_link_repository
        self.uow = uow

    def execute(self, input: ViewExternalLinkInput) -> dict:
        token_hash = hashlib.sha256(input.token.encode()).hexdigest()
        with self.uow as session:
            link = self.repo.find_by_token_hash(token_hash)
            if link is None:
                raise ResourceNotFound("link not found")
            if link.revoked_at is not None:
                raise Gone("link already used")
            if datetime.now(UTC) > link.expires_at.replace(tzinfo=UTC):
                raise Gone("link expired")

            publication = link.publication
            content = publication.content
            selected_image = self.repo.selected_image_for_content(content.id)
            thumbnail_url = selected_image.image_url if selected_image else None

            link.last_accessed_at = datetime.now(UTC)
            session.add(ApprovalEvent(
                publication_id=publication.id,
                actor_type="external_client",
                actor_external_email=link.client_email,
                actor_external_name=link.client_name,
                event_type="link_accessed",
            ))

            return {
                "content_title": content.title,
                "content_caption": content.caption,
                "thumbnail_url": thumbnail_url,
                "platform": publication.platform,
                "scheduled_at": publication.scheduled_at.isoformat() if publication.scheduled_at else None,
            }
