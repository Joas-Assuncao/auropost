"""ExternalLinkRepository — magic links de aprovação externa."""

from __future__ import annotations

import uuid

from sqlalchemy.orm import Session

from src.application.contracts.repository import Repository
from src.infra.database.models.legacy.content import (
    ApprovalEvent,
    ContentImage,
    ExternalApprovalLink,
)
from src.infra.database.models.legacy.user import User
from src.kernel.di.injectable import injectable


@injectable
class ExternalLinkRepository(Repository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, link: ExternalApprovalLink) -> ExternalApprovalLink:
        self.session.add(link)
        self.session.flush()
        self.session.refresh(link)
        return link

    def find_by_id_for_publication(
        self, link_id: uuid.UUID, publication_id: uuid.UUID
    ) -> ExternalApprovalLink | None:
        return (
            self.session.query(ExternalApprovalLink)
            .filter(ExternalApprovalLink.id == link_id, ExternalApprovalLink.publication_id == publication_id)
            .first()
        )

    def add_event(self, event: ApprovalEvent) -> None:
        self.session.add(event)

    def find_user(self, user_id: uuid.UUID) -> User | None:
        return self.session.query(User).filter(User.id == user_id).first()

    def find_by_token_hash(self, token_hash: str) -> ExternalApprovalLink | None:
        return (
            self.session.query(ExternalApprovalLink)
            .filter(ExternalApprovalLink.token_hash == token_hash)
            .first()
        )

    def selected_image_for_content(self, content_id) -> ContentImage | None:
        return (
            self.session.query(ContentImage)
            .filter(ContentImage.content_id == content_id, ContentImage.selected.is_(True))
            .first()
        )
