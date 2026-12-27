"""AcceptInviteUseCase — POST /invites/{token}/accept."""

from __future__ import annotations

import hashlib
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime

from src.application.errors.application.conflict import Conflict
from src.application.errors.application.forbidden import Forbidden
from src.application.errors.application.gone import Gone
from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.services.authorization import find_user, require_user_id
from src.infra.database.repositories.organization_invite_repository import (
    OrganizationInviteRepository,
)
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable


@dataclass
class AcceptInviteInput:
    token: str
    account_id: str


@dataclass
class AcceptInviteResult:
    organization_id: uuid.UUID
    role: str


@injectable
class AcceptInviteUseCase:
    def __init__(self, organization_invite_repository: OrganizationInviteRepository, uow: UnitOfWork) -> None:
        self.repo = organization_invite_repository
        self.uow = uow

    def execute(self, input: AcceptInviteInput) -> AcceptInviteResult:
        user_id = require_user_id(input.account_id)
        token_hash = hashlib.sha256(input.token.encode()).hexdigest()
        with self.uow as session:
            invite = self.repo.find_by_token_hash(token_hash)
            if invite is None:
                raise ResourceNotFound("invite not found")
            if invite.revoked_at is not None:
                raise Gone("invite has been revoked")
            if invite.accepted_at is not None:
                raise Gone("invite already accepted")
            if invite.expires_at < datetime.now(UTC):
                raise Gone("invite has expired")

            user = find_user(session, user_id)
            if user is None or user.email.lower() != invite.email.lower():
                raise Forbidden("logged-in user email does not match invite email")
            if self.repo.find_membership(invite.organization_id, user.id) is not None:
                raise Conflict("user is already a member")

            self.repo.add_membership(invite.organization_id, user.id, invite.role)
            invite.accepted_at = datetime.now(UTC)
            return AcceptInviteResult(organization_id=invite.organization_id, role=invite.role)
