"""ApprovalRepository — approvers e events de uma publication."""

from __future__ import annotations

import uuid

from sqlalchemy.orm import Session

from src.application.contracts.repository import Repository
from src.infra.database.models.legacy.content import ApprovalEvent, ContentApprover
from src.infra.database.models.legacy.user import OrganizationUser, User
from src.kernel.di.injectable import injectable


@injectable
class ApprovalRepository(Repository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def find_member_with_roles(
        self, organization_id: uuid.UUID, user_id: uuid.UUID, roles: list[str]
    ) -> OrganizationUser | None:
        return (
            self.session.query(OrganizationUser)
            .filter(
                OrganizationUser.organization_id == organization_id,
                OrganizationUser.user_id == user_id,
                OrganizationUser.role.in_(roles),
            )
            .first()
        )

    def find_approver(self, publication_id: uuid.UUID, user_id: uuid.UUID) -> ContentApprover | None:
        return (
            self.session.query(ContentApprover)
            .filter(ContentApprover.publication_id == publication_id, ContentApprover.user_id == user_id)
            .first()
        )

    def find_user(self, user_id: uuid.UUID) -> User | None:
        return self.session.query(User).filter(User.id == user_id).first()

    def add_approver(self, publication_id: uuid.UUID, user_id: uuid.UUID, assigned_by: uuid.UUID) -> ContentApprover:
        approver = ContentApprover(publication_id=publication_id, user_id=user_id, position=0, assigned_by=assigned_by)
        self.session.add(approver)
        return approver

    def add_event(self, event: ApprovalEvent) -> None:
        self.session.add(event)

    def flush(self) -> None:
        self.session.flush()

    def list_approvers(self, publication_id: uuid.UUID) -> list[tuple[ContentApprover, User | None]]:
        approvers = (
            self.session.query(ContentApprover)
            .filter(ContentApprover.publication_id == publication_id)
            .all()
        )
        result = []
        for ca in approvers:
            u = self.session.query(User).filter(User.id == ca.user_id).first()
            result.append((ca, u))
        return result

    def list_events(self, publication_id: uuid.UUID) -> list[tuple[ApprovalEvent, User | None]]:
        events = (
            self.session.query(ApprovalEvent)
            .filter(ApprovalEvent.publication_id == publication_id)
            .order_by(ApprovalEvent.created_at.asc())
            .all()
        )
        result = []
        for ev in events:
            u = None
            if ev.actor_user_id:
                u = self.session.query(User).filter(User.id == ev.actor_user_id).first()
            result.append((ev, u))
        return result
