"""ScheduleRepository — ContentPublication (agendamentos) e dados relacionados."""

from __future__ import annotations

import uuid

from sqlalchemy.orm import Session, selectinload

from src.application.contracts.repository import Repository
from src.infra.database.models.legacy.content import (
    ApprovalEvent,
    Content,
    ContentPublication,
)
from src.infra.database.models.legacy.user import User
from src.kernel.di.injectable import injectable


@injectable
class ScheduleRepository(Repository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def find_content_in_workspace(self, content_id: uuid.UUID, workspace_id: uuid.UUID) -> Content | None:
        return (
            self.session.query(Content)
            .filter(Content.id == content_id, Content.workspace_id == workspace_id, Content.deleted_at.is_(None))
            .first()
        )

    def list_for_workspace(self, workspace_id: uuid.UUID) -> list[ContentPublication]:
        return (
            self.session.query(ContentPublication)
            .join(Content, Content.id == ContentPublication.content_id)
            .options(selectinload(ContentPublication.content).selectinload(Content.images))
            .filter(Content.workspace_id == workspace_id, Content.deleted_at.is_(None))
            .order_by(ContentPublication.scheduled_at.is_(None), ContentPublication.scheduled_at.asc())
            .all()
        )

    def refresh(self, publication: ContentPublication) -> ContentPublication:
        self.session.flush()
        self.session.refresh(publication)
        return publication

    def add_event(self, event: ApprovalEvent) -> None:
        self.session.add(event)

    def find_user(self, user_id: uuid.UUID) -> User | None:
        return self.session.query(User).filter(User.id == user_id).first()
