"""SendInviteUseCase — cria/renova convite e envia e-mail (POST /organizations/{org_id}/invites)."""

from __future__ import annotations

import hashlib
import secrets
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from src.application.errors.application.conflict import Conflict
from src.application.errors.application.forbidden import Forbidden
from src.application.services.authorization import get_user_org_ids, require_user_id
from src.infra.database.models.legacy.organization import OrganizationInvite
from src.infra.database.repositories.organization_invite_repository import (
    OrganizationInviteRepository,
)
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable
from src.shared.config.env import FRONTEND_URL

INVITE_EXPIRY_DAYS = 7
INVITE_ROLE = "manager"


@dataclass
class SendInviteInput:
    org_id: str
    email: str
    account_id: str


@dataclass
class SendInviteResult:
    id: uuid.UUID
    email: str
    role: str
    expires_at: datetime


@injectable
class SendInviteUseCase:
    def __init__(self, organization_invite_repository: OrganizationInviteRepository, uow: UnitOfWork) -> None:
        self.repo = organization_invite_repository
        self.uow = uow

    def execute(self, input: SendInviteInput) -> SendInviteResult:
        user_id = require_user_id(input.account_id)
        org_id = uuid.UUID(input.org_id)
        email = input.email.lower().strip()

        token = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(token.encode()).hexdigest()
        expires_at = datetime.now(UTC) + timedelta(days=INVITE_EXPIRY_DAYS)

        with self.uow as session:
            if org_id not in get_user_org_ids(session, user_id):
                raise Forbidden("access denied")
            if self.repo.find_member_by_email(org_id, email) is not None:
                raise Conflict("user is already a member")

            invite = self.repo.find_open_by_email(org_id, email)
            if invite is not None:
                invite.token_hash = token_hash
                invite.expires_at = expires_at
            else:
                invite = self.repo.add(
                    OrganizationInvite(
                        organization_id=org_id,
                        email=email,
                        role=INVITE_ROLE,
                        token_hash=token_hash,
                        expires_at=expires_at,
                        created_by=user_id,
                    )
                )
            invite_id = invite.id
            org = self.repo.find_organization(org_id)
            org_name = org.name if org else ""

        from src.infra.gateways.email.sender import (
            send_organization_invite,  # noqa: PLC0415
        )

        send_organization_invite(email, org_name, f"{FRONTEND_URL}/invite/{token}", INVITE_EXPIRY_DAYS)
        return SendInviteResult(id=invite_id, email=email, role=INVITE_ROLE, expires_at=expires_at)
