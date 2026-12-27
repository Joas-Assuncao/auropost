"""GetOrganizationUseCase — retorna a primeira organização do usuário."""

from __future__ import annotations

from dataclasses import dataclass

from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.services.authorization import require_user_id
from src.infra.database.repositories.organization_membership_repository import (
    OrganizationMembershipRepository,
)
from src.kernel.di.injectable import injectable


@dataclass
class GetOrganizationInput:
    account_id: str


@injectable
class GetOrganizationUseCase:
    def __init__(self, organization_membership_repository: OrganizationMembershipRepository) -> None:
        self.repo = organization_membership_repository

    def execute(self, input: GetOrganizationInput) -> dict:
        user_id = require_user_id(input.account_id)
        membership = self.repo.first_membership_for_user(user_id)
        if membership is None:
            raise ResourceNotFound("organization not found")
        org = self.repo.find_organization(membership.organization_id)
        if org is None:
            raise ResourceNotFound("organization not found")
        return {
            "id": str(org.id),
            "name": org.name,
            "created_at": org.created_at.isoformat() if org.created_at else None,
        }
