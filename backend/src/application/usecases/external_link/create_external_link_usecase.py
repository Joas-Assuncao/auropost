"""CreateExternalLinkUseCase — POST /schedules/{schedule_id}/external-links (magic link)."""

from __future__ import annotations

import hashlib
import secrets
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from src.application.services.authorization import (
    assert_schedule_access,
    require_user_id,
)
from src.infra.database.models.legacy.content import ApprovalEvent, ExternalApprovalLink
from src.infra.database.repositories.external_link_repository import (
    ExternalLinkRepository,
)
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable
from src.shared.config.env import FRONTEND_URL


@dataclass
class CreateExternalLinkInput:
    schedule_id: str
    account_id: str
    expires_in_days: int
    client_email: str | None
    client_name: str | None


@dataclass
class ExternalLinkCreated:
    id: uuid.UUID
    portal_url: str
    expires_at: datetime
    client_email: str | None
    client_name: str | None


@injectable
class CreateExternalLinkUseCase:
    def __init__(self, external_link_repository: ExternalLinkRepository, uow: UnitOfWork) -> None:
        self.repo = external_link_repository
        self.uow = uow

    def execute(self, input: CreateExternalLinkInput) -> ExternalLinkCreated:
        requester_id = require_user_id(input.account_id)
        schedule_id = uuid.UUID(input.schedule_id)
        token = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(token.encode()).hexdigest()
        expires_at = datetime.now(UTC) + timedelta(days=input.expires_in_days)

        with self.uow as session:
            publication, content, _workspace = assert_schedule_access(session, schedule_id, requester_id)
            link = self.repo.add(
                ExternalApprovalLink(
                    publication_id=publication.id,
                    token_hash=token_hash,
                    created_by=requester_id,
                    expires_at=expires_at,
                    client_email=input.client_email,
                    client_name=input.client_name,
                )
            )
            self.repo.add_event(
                ApprovalEvent(
                    publication_id=publication.id,
                    actor_type="internal_user",
                    actor_user_id=requester_id,
                    event_type="link_created",
                )
            )
            link_id = link.id
            content_title = content.title

        portal_url = f"{FRONTEND_URL}/external/approval/{token}"
        if input.client_email:
            from src.infra.gateways.email.sender import (
                send_external_link,  # noqa: PLC0415
            )

            send_external_link(
                input.client_email, input.client_name or "", content_title, portal_url, input.expires_in_days
            )

        return ExternalLinkCreated(
            id=link_id,
            portal_url=portal_url,
            expires_at=expires_at,
            client_email=input.client_email,
            client_name=input.client_name,
        )
