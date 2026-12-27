"""ListInvitesUseCase — convites pendentes da organização (GET /organizations/{org_id}/invites)."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import UTC, datetime

from src.application.errors.application.forbidden import Forbidden
from src.application.services.authorization import get_user_org_ids, require_user_id
from src.infra.database.repositories.organization_invite_repository import (
    OrganizationInviteRepository,
)
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable


@dataclass
class ListInvitesInput:
    org_id: str
    account_id: str


@injectable
class ListInvitesUseCase:
    def __init__(self, organization_invite_repository: OrganizationInviteRepository, uow: UnitOfWork) -> None:
        self.repo = organization_invite_repository
        self.uow = uow

    def execute(self, input: ListInvitesInput) -> list[dict]:
        user_id = require_user_id(input.account_id)
        org_id = uuid.UUID(input.org_id)
        with self.uow as session:
            if org_id not in get_user_org_ids(session, user_id):
                raise Forbidden("access denied")
            invites = self.repo.list_pending(org_id, datetime.now(UTC))
            return [
                {
                    "id": str(inv.id),
                    "email": inv.email,
                    "role": inv.role,
                    "expires_at": inv.expires_at.isoformat(),
                    "created_at": inv.created_at.isoformat(),
                }
                for inv in invites
            ]
