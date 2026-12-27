"""GoogleCallbackUseCase — troca o code por tokens e garante User + Organization no banco."""

from __future__ import annotations

import logging
from dataclasses import dataclass

from src.application.entities.user import User
from src.infra.database.repositories.organization_repository import (
    OrganizationRepository,
)
from src.infra.database.repositories.user_repository import UserRepository
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.infra.gateways.auth.origin_state import verify_origin
from src.infra.gateways.auth_gateway import AuthGateway
from src.infra.services.organization_bootstrap import bootstrap_organization_for_user
from src.kernel.di.injectable import injectable
from src.shared.config.env import API_BASE_URL

logger = logging.getLogger(__name__)

GOOGLE_CALLBACK_PATH = "/auth/google/callback"


@dataclass
class GoogleCallbackInput:
    code: str
    state: str | None = None


@dataclass
class GoogleCallbackResult:
    id_token: str
    refresh_token: str
    origin: str | None


@injectable
class GoogleCallbackUseCase:
    def __init__(
        self,
        auth_gateway: AuthGateway,
        user_repository: UserRepository,
        organization_repository: OrganizationRepository,
        uow: UnitOfWork,
    ) -> None:
        self.auth_gateway = auth_gateway
        self.users = user_repository
        self.organizations = organization_repository
        self.uow = uow

    def execute(self, input: GoogleCallbackInput) -> GoogleCallbackResult:
        tokens = self.auth_gateway.exchange_code_for_tokens(input.code, f"{API_BASE_URL}{GOOGLE_CALLBACK_PATH}")
        self._ensure_user_and_organization(tokens.id_token)
        origin = verify_origin(input.state) if input.state else None
        return GoogleCallbackResult(id_token=tokens.id_token, refresh_token=tokens.refresh_token, origin=origin)

    def _ensure_user_and_organization(self, id_token: str) -> None:
        """Upsert best-effort: falha aqui nunca bloqueia o login (mesma semântica do legacy)."""
        if not id_token:
            return
        claims = self.auth_gateway.unverified_claims(id_token)
        if not claims:
            logger.warning("Failed to decode id_token claims; skipping user upsert")
            return
        email = claims.get("email")
        cognito_sub = claims.get("sub")
        if not email or not cognito_sub:
            logger.warning("id_token missing email/sub; skipping user upsert")
            return
        name = claims.get("name") or email.split("@", 1)[0]
        identities = claims.get("identities") or [{}]
        google_id = identities[0].get("userId") if identities else None

        try:
            sync_claim = False
            with self.uow as session:
                user = self.users.find_by_cognito_sub(cognito_sub)
                if user is None:
                    user = self.users.find_by_email(email)
                    if user is not None:
                        # Conta pré-existente (email/senha) logando com identidade federada.
                        user.cognito_sub = cognito_sub
                        if google_id and not user.google_id:
                            user.google_id = google_id
                        self.users.save(user)
                        session.flush()
                        sync_claim = True

                if user is None:
                    user = User(email=email, name=name, cognito_sub=cognito_sub, google_id=google_id)
                    self.users.save(user)
                    session.flush()
                    bootstrap_organization_for_user(self.organizations, user)
                    sync_claim = True
                    logger.info("Created User+Organization for Google signup. email=%s", email)
                elif self.organizations.find_membership_by_user_id(user.id) is None:
                    bootstrap_organization_for_user(self.organizations, user)
                    logger.info("Created default Organization for existing user. email=%s", email)
                user_id = user.id
        except Exception:
            logger.exception("Failed to upsert User/Organization from Google callback")
            return

        if sync_claim:
            self.auth_gateway.update_db_user_id(cognito_sub, str(user_id))
