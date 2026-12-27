"""
OrganizationBootstrap — cria organização padrão + membership para novo usuário.

Mesma lógica de shared/services/organization_bootstrap.py, adaptada para
trabalhar com as entidades e repositórios da nova arquitetura (sync).
Chamado dentro de UnitOfWork no RegisterUseCase.
"""

from __future__ import annotations

from src.application.entities.organization import Organization, OrganizationUser
from src.application.entities.user import User
from src.infra.database.repositories.organization_repository import (
    OrganizationRepository,
)


def derive_org_name_from_email(email: str) -> str:
    return email.split("@", 1)[0]


def bootstrap_organization_for_user(
    org_repo: OrganizationRepository,
    user: User,
) -> Organization:
    """
    Cria uma organização padrão com o nome derivado do email do usuário
    e adiciona o usuário como owner.

    Deve ser chamado dentro de um UnitOfWork (com flush antes de commit).
    """
    org = Organization(name=derive_org_name_from_email(user.email))
    org_repo.save_organization(org)

    membership = OrganizationUser(
        organization_id=org.id,
        user_id=user.id,
        role="owner",
    )
    org_repo.save_membership(membership)

    return org
