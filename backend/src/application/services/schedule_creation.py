from __future__ import annotations

import uuid

from sqlalchemy.orm import Session

from src.application.services.content.formats import can_publish_to
from src.infra.database.models.legacy.content import (
    Content,
    ContentPublication,
    ContentStatus,
    PublicationStatus,
)
from src.infra.database.models.legacy.social import SocialAccount

SCHEDULABLE_CONTENT_STATUSES = {
    ContentStatus.draft,
    ContentStatus.review,
    ContentStatus.approved,
    ContentStatus.ready,
}


class ScheduleCreationError(Exception):
    def __init__(self, status_code: int, detail: str) -> None:
        self.status_code = status_code
        self.detail = detail
        super().__init__(detail)


def create_pending_schedule(
    session: Session,
    content: Content,
    workspace_id: uuid.UUID,
    platform: str,
    scheduled_at,
) -> ContentPublication:
    """Cria um ContentPublication em pending_approval para `content`.

    Levanta ScheduleCreationError quando o conteúdo/plataforma/conta social
    não permitem agendamento; o chamador decide como tratar (HTTP 4xx,
    log-and-skip, etc).
    """
    if content.status not in SCHEDULABLE_CONTENT_STATUSES:
        raise ScheduleCreationError(
            409, f"content cannot be scheduled from status '{content.status}'"
        )

    if not can_publish_to(content.content_type, platform):
        raise ScheduleCreationError(
            422, f"content_type '{content.content_type}' cannot be published to '{platform}'"
        )

    social_account = (
        session.query(SocialAccount)
        .filter(
            SocialAccount.workspace_id == workspace_id,
            SocialAccount.platform == platform,
            SocialAccount.deleted_at.is_(None),
        )
        .first()
    )
    if social_account is None:
        raise ScheduleCreationError(
            422, f"no connected {platform} account for this workspace"
        )

    publication = ContentPublication(
        content_id=content.id,
        social_account_id=social_account.id,
        platform=platform,
        scheduled_at=scheduled_at,
        status=PublicationStatus.pending_approval,
    )
    session.add(publication)

    if content.status == ContentStatus.draft:
        content.status = ContentStatus.approved

    return publication
