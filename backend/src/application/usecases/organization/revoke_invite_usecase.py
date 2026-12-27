"""RevokeInviteUseCase — DELETE /organizations/{org_id}/invites/{invite_id}."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import UTC, datetime

from src.application.errors.application.conflict import Conflict
from src.application.errors.application.forbidden import Forbidden
from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.services.authorization import get_user_org_ids, require_user_id
from src.infra.database.repositories.organization_invite_repository import (
    OrganizationInviteRepository,
)
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable


@dataclass
class RevokeInviteInput:
    org_id: str
    invite_id: str
    account_id: str


@injectable
class RevokeInviteUseCase:
    def __init__(self, organization_invite_repository: OrganizationInviteRepository, uow: UnitOfWork) -> None:
        self.repo = organization_invite_repository
        self.uow = uow

    def execute(self, input: RevokeInviteInput) -> None:
        user_id = require_user_id(input.account_id)
        org_id = uuid.UUID(input.org_id)
        invite_id = uuid.UUID(input.invite_id)
        with self.uow as session:
            if org_id not in get_user_org_ids(session, user_id):
                raise Forbidden("access denied")
            invite = self.repo.find_by_id_in_org(invite_id, org_id)
            if invite is None:
                raise ResourceNotFound("invite not found")
            if invite.revoked_at is not None:
                raise Conflict("invite already revoked")
            invite.revoked_at = datetime.now(UTC)
