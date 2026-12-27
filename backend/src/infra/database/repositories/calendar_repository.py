"""CalendarRepository — publications scheduled for a month."""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy.orm import Session, selectinload

from src.application.contracts.repository import Repository
from src.infra.database.models.legacy.content import Content, ContentPublication
from src.kernel.di.injectable import injectable

SCHEDULED_STATUSES = ("scheduled", "publishing", "published")


@injectable
class CalendarRepository(Repository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_publications_in_range(
        self,
        workspace_id: uuid.UUID,
        start: datetime,
        end: datetime,
    ) -> list[ContentPublication]:
        return (
            self.session.query(ContentPublication)
            .join(Content, Content.id == ContentPublication.content_id)
            .options(selectinload(ContentPublication.content).selectinload(Content.images))
            .filter(
                Content.workspace_id == workspace_id,
                Content.deleted_at.is_(None),
                ContentPublication.scheduled_at >= start,
                ContentPublication.scheduled_at <= end,
                ContentPublication.status.in_(SCHEDULED_STATUSES),
            )
            .order_by(ContentPublication.scheduled_at.asc())
            .all()
        )
