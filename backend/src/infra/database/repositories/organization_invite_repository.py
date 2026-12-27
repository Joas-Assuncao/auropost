"""OrganizationInviteRepository — convites de organização e memberships relacionadas."""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy.orm import Session

from src.application.contracts.repository import Repository
from src.infra.database.models.legacy.organization import (
    Organization,
    OrganizationInvite,
)
from src.infra.database.models.legacy.user import OrganizationUser, User
from src.kernel.di.injectable import injectable


@injectable
class OrganizationInviteRepository(Repository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def find_by_token_hash(self, token_hash: str) -> OrganizationInvite | None:
        return (
            self.session.query(OrganizationInvite)
            .filter(OrganizationInvite.token_hash == token_hash)
            .first()
        )

    def find_by_id_in_org(self, invite_id: uuid.UUID, org_id: uuid.UUID) -> OrganizationInvite | None:
        return (
            self.session.query(OrganizationInvite)
            .filter(OrganizationInvite.id == invite_id, OrganizationInvite.organization_id == org_id)
            .first()
        )

    def find_open_by_email(self, org_id: uuid.UUID, email: str) -> OrganizationInvite | None:
        return (
            self.session.query(OrganizationInvite)
            .filter(
                OrganizationInvite.organization_id == org_id,
                OrganizationInvite.email == email,
                OrganizationInvite.accepted_at.is_(None),
                OrganizationInvite.revoked_at.is_(None),
            )
            .first()
        )

    def list_pending(self, org_id: uuid.UUID, now: datetime) -> list[OrganizationInvite]:
        return (
            self.session.query(OrganizationInvite)
            .filter(
                OrganizationInvite.organization_id == org_id,
                OrganizationInvite.accepted_at.is_(None),
                OrganizationInvite.revoked_at.is_(None),
                OrganizationInvite.expires_at > now,
            )
            .order_by(OrganizationInvite.created_at.desc())
            .all()
        )

    def add(self, invite: OrganizationInvite) -> OrganizationInvite:
        self.session.add(invite)
        self.session.flush()
        self.session.refresh(invite)
        return invite

    def find_organization(self, org_id: uuid.UUID) -> Organization | None:
        return self.session.query(Organization).filter(Organization.id == org_id).first()

    def find_member_by_email(self, org_id: uuid.UUID, email: str) -> OrganizationUser | None:
        return (
            self.session.query(OrganizationUser)
            .join(User, User.id == OrganizationUser.user_id)
            .filter(OrganizationUser.organization_id == org_id, User.email == email)
            .first()
        )

    def find_membership(self, org_id: uuid.UUID, user_id: uuid.UUID) -> OrganizationUser | None:
        return (
            self.session.query(OrganizationUser)
            .filter(OrganizationUser.organization_id == org_id, OrganizationUser.user_id == user_id)
            .first()
        )

    def add_membership(self, org_id: uuid.UUID, user_id: uuid.UUID, role: str) -> OrganizationUser:
        membership = OrganizationUser(organization_id=org_id, user_id=user_id, role=role)
        self.session.add(membership)
        return membership
