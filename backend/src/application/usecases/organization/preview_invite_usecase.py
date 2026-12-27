"""PreviewInviteUseCase — GET /invites/{token} (público)."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from datetime import UTC, datetime

from src.application.errors.application.resource_not_found import ResourceNotFound
from src.infra.database.repositories.organization_invite_repository import (
    OrganizationInviteRepository,
)
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable


@dataclass
class PreviewInviteInput:
    token: str


@injectable
class PreviewInviteUseCase:
    def __init__(self, organization_invite_repository: OrganizationInviteRepository, uow: UnitOfWork) -> None:
        self.repo = organization_invite_repository
        self.uow = uow

    def execute(self, input: PreviewInviteInput) -> dict:
        token_hash = hashlib.sha256(input.token.encode()).hexdigest()
        with self.uow:
            invite = self.repo.find_by_token_hash(token_hash)
            if invite is None:
                raise ResourceNotFound("invite not found")

            if invite.revoked_at is not None:
                status = "revoked"
            elif invite.accepted_at is not None:
                status = "accepted"
            elif invite.expires_at < datetime.now(UTC):
                status = "expired"
            else:
                status = "pending"

            org = self.repo.find_organization(invite.organization_id)
            return {
                "organization_name": org.name if org else "",
                "email": invite.email,
                "role": invite.role,
                "expires_at": invite.expires_at.isoformat(),
                "status": status,
            }
