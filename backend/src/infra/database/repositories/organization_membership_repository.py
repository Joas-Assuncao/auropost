"""OrganizationMembershipRepository — leitura de OrganizationUser e Organization."""

from __future__ import annotations

import uuid

from sqlalchemy.orm import Session

from src.application.contracts.repository import Repository
from src.infra.database.models.legacy.organization import Organization
from src.infra.database.models.legacy.user import OrganizationUser, User
from src.kernel.di.injectable import injectable


@injectable
class OrganizationMembershipRepository(Repository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def first_membership_for_user(self, user_id: uuid.UUID) -> OrganizationUser | None:
        return (
            self.session.query(OrganizationUser)
            .filter(OrganizationUser.user_id == user_id)
            .first()
        )

    def list_memberships_for_user(self, user_id: uuid.UUID) -> list[OrganizationUser]:
        return (
            self.session.query(OrganizationUser)
            .filter(OrganizationUser.user_id == user_id)
            .all()
        )

    def find_organization(self, org_id: uuid.UUID) -> Organization | None:
        return (
            self.session.query(Organization)
            .filter(Organization.id == org_id)
            .first()
        )

    def list_members(self, org_id: uuid.UUID) -> list[tuple[OrganizationUser, User | None]]:
        memberships = (
            self.session.query(OrganizationUser)
            .filter(OrganizationUser.organization_id == org_id)
            .all()
        )
        result: list[tuple[OrganizationUser, User | None]] = []
        for m in memberships:
            u = self.session.query(User).filter(User.id == m.user_id).first()
            result.append((m, u))
        return result
