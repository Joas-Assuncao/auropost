"""ListOrganizationMembersUseCase — lista membros de uma organização."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from src.application.errors.application.forbidden import Forbidden
from src.application.services.authorization import get_user_org_ids, require_user_id
from src.infra.database.repositories.organization_membership_repository import (
    OrganizationMembershipRepository,
)
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable


@dataclass
class ListMembersInput:
    org_id: str
    account_id: str


@injectable
class ListOrganizationMembersUseCase:
    def __init__(
        self,
        organization_membership_repository: OrganizationMembershipRepository,
        uow: UnitOfWork,
    ) -> None:
        self.repo = organization_membership_repository
        self.uow = uow

    def execute(self, input: ListMembersInput) -> list[dict]:
        user_id = require_user_id(input.account_id)
        org_id = uuid.UUID(input.org_id)
        with self.uow as session:
            if org_id not in get_user_org_ids(session, user_id):
                raise Forbidden("access denied")
            rows = self.repo.list_members(org_id)
        return [
            {
                "id": str(m.id),
                "user_id": str(m.user_id),
                "user_name": u.name if u else "",
                "user_email": u.email if u else "",
                "role": m.role,
                "joined_at": m.created_at.isoformat() if m.created_at else None,
            }
            for (m, u) in rows
        ]
