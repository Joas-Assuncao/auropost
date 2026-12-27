"""Resolução do workspace de onboarding do usuário autenticado (porta de `shared/services/workspace_helpers`).

O onboarding não recebe `workspace_id`: usa o workspace mais recente da primeira organização do usuário,
provisionando um (com OnboardingProfile) no primeiro acesso.
"""

from __future__ import annotations

import uuid

from src.application.errors.application.resource_not_found import ResourceNotFound
from src.infra.database.models.legacy.organization import Workspace
from src.infra.database.repositories.onboarding_repository import OnboardingRepository


def resolve_user_id(repo: OnboardingRepository, account_id: str | None, email: str | None) -> uuid.UUID:
    if account_id:
        try:
            return uuid.UUID(account_id)
        except ValueError:
            pass
    user_id = repo.find_user_id_by_email(email) if email else None
    if user_id is None:
        raise ResourceNotFound("User not found")
    return user_id


def resolve_onboarding_workspace(repo: OnboardingRepository, account_id: str | None, email: str | None) -> Workspace:
    user_id = resolve_user_id(repo, account_id, email)
    membership = repo.first_membership(user_id)
    if membership is None:
        raise ResourceNotFound("No workspace found for this user")
    workspace = repo.latest_workspace(membership.organization_id)
    if workspace is None:
        name = email.split("@")[0] if email else "My Brand"
        workspace = repo.provision_workspace(membership.organization_id, name)
    return workspace
