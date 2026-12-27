"""DecideExternalLinkUseCase — POST /external/approval/{token}/decide (público, uso único)."""

from __future__ import annotations

import hashlib
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime

from src.application.errors.application.conflict import Conflict
from src.application.errors.application.gone import Gone
from src.application.errors.application.resource_not_found import ResourceNotFound
from src.infra.database.models.legacy.content import (
    ApprovalEvent,
    ContentStatus,
    PublicationStatus,
)
from src.infra.database.repositories.external_link_repository import (
    ExternalLinkRepository,
)
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable
from src.shared.config.env import FRONTEND_URL


@dataclass
class DecideExternalLinkInput:
    token: str
    decision: str
    name: str
    email: str
    note: str | None = None


@dataclass
class ExternalDecision:
    status: str
    decision: str


@injectable
class DecideExternalLinkUseCase:
    def __init__(self, external_link_repository: ExternalLinkRepository, uow: UnitOfWork) -> None:
        self.repo = external_link_repository
        self.uow = uow

    def execute(self, input: DecideExternalLinkInput) -> ExternalDecision:
        token_hash = hashlib.sha256(input.token.encode()).hexdigest()
        from src.infra.gateways.scheduler.factory import get_scheduler  # noqa: PLC0415

        scheduler = get_scheduler()

        with self.uow:
            link = self.repo.find_by_token_hash(token_hash)
            if link is None:
                raise ResourceNotFound("link not found")
            if link.revoked_at is not None:
                raise Gone("link already used")
            if datetime.now(UTC) > link.expires_at.replace(tzinfo=UTC):
                raise Gone("link expired")

            publication = link.publication
            content = publication.content
            if publication.status != PublicationStatus.pending_approval:
                raise Conflict(f"schedule cannot be decided from status '{publication.status}'")

            if input.decision == "approve":
                publication.status = PublicationStatus.scheduled
                if content.status not in (ContentStatus.ready, ContentStatus.archived):
                    content.status = ContentStatus.approved
                event_type = "approved"
                scheduler.create_schedule(
                    publication_id=publication.id,
                    platform=publication.platform,
                    scheduled_at=publication.scheduled_at,
                )
                scheduler.delete_reminders(publication.id)
            else:
                publication.status = PublicationStatus.canceled
                event_type = "rejected"
                scheduler.delete_schedule(publication.id)
                scheduler.delete_reminders(publication.id)

            link.revoked_at = datetime.now(UTC)
            link.client_name = input.name
            link.client_email = input.email
            self.repo.add_event(
                ApprovalEvent(
                    publication_id=publication.id,
                    actor_type="external_client",
                    actor_external_email=input.email,
                    actor_external_name=input.name,
                    event_type=event_type,
                    note=input.note,
                )
            )

            creator = self.repo.find_user(uuid.UUID(str(link.created_by)))
            creator_email = creator.email if creator else None
            creator_name = creator.name if creator else None
            content_title = content.title
            workspace_id = content.workspace_id
            publication_id = publication.id
            new_status = publication.status

        if creator_email:
            from src.infra.gateways.email.sender import (
                send_external_decision_to_manager,  # noqa: PLC0415
            )

            send_external_decision_to_manager(
                creator_email,
                creator_name,
                input.name,
                input.email,
                content_title,
                event_type,
                input.note,
                f"{FRONTEND_URL}/workspaces/{workspace_id}/schedules/{publication_id}",
            )

        return ExternalDecision(status=str(new_status), decision=input.decision)
