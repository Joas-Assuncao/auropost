"""
OrganizationRepository — repositório de organizações e memberships (sync).
"""

from __future__ import annotations

import uuid as _uuid

from sqlalchemy.orm import Session

from src.application.contracts.repository import Repository
from src.application.entities.organization import Organization, OrganizationUser
from src.infra.database.models.organization_model import (
    OrganizationModel,
    OrganizationUserModel,
)
from src.kernel.di.injectable import injectable


@injectable
class OrganizationRepository(Repository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def save_organization(self, org: Organization) -> None:
        model = OrganizationModel(
            id=_uuid.UUID(org.id) if isinstance(org.id, str) else org.id,
            name=org.name,
        )
        self.session.add(model)
        self.session.flush()

    def save_membership(self, membership: OrganizationUser) -> None:
        model = OrganizationUserModel(
            id=_uuid.UUID(membership.id) if isinstance(membership.id, str) else membership.id,
            organization_id=(
                _uuid.UUID(membership.organization_id)
                if isinstance(membership.organization_id, str)
                else membership.organization_id
            ),
            user_id=(
                _uuid.UUID(membership.user_id)
                if isinstance(membership.user_id, str)
                else membership.user_id
            ),
            role=membership.role,
        )
        self.session.add(model)
        self.session.flush()

    def find_membership_by_user_id(self, user_id: str) -> OrganizationUser | None:
        uid = _uuid.UUID(user_id) if isinstance(user_id, str) else user_id
        model = (
            self.session.query(OrganizationUserModel)
            .filter(OrganizationUserModel.user_id == uid)
            .first()
        )
        if model is None:
            return None
        return OrganizationUser(
            id=str(model.id),
            organization_id=str(model.organization_id),
            user_id=str(model.user_id),
            role=model.role,
            created_at=model.created_at,
        )
