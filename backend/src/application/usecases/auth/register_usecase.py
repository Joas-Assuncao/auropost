"""
RegisterUseCase — cria conta no Cognito, persiste User no banco
e retorna tokens de autenticação (login automático após registro).
"""

from __future__ import annotations

from dataclasses import dataclass

from src.application.entities.user import User
from src.infra.database.repositories.organization_repository import (
    OrganizationRepository,
)
from src.infra.database.repositories.user_repository import UserRepository
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.infra.gateways.auth_gateway import AuthGateway, LoginResult
from src.infra.services.organization_bootstrap import bootstrap_organization_for_user
from src.kernel.di.injectable import injectable


@dataclass
class RegisterInput:
    email: str
    password: str
    name: str


@injectable
class RegisterUseCase:
    def __init__(
        self,
        auth_gateway: AuthGateway,
        user_repository: UserRepository,
        organization_repository: OrganizationRepository,
        uow: UnitOfWork,
    ) -> None:
        self.auth_gateway = auth_gateway
        self.user_repository = user_repository
        self.organization_repository = organization_repository
        self.uow = uow

    def execute(self, input: RegisterInput) -> LoginResult:
        # 1. Cria no Cognito (lança ClientError se email já existe)
        register_result = self.auth_gateway.register(
            email=input.email,
            password=input.password,
        )

        # 2. Persiste User + Organization no banco
        user = User(
            email=input.email,
            name=input.name,
            cognito_sub=register_result.cognito_sub,
        )

        with self.uow as session:
            self.user_repository.save(user)
            session.flush()
            bootstrap_organization_for_user(self.organization_repository, user)

        # 3. Seta custom:db_user_id no Cognito (non-fatal)
        self.auth_gateway.update_db_user_id(input.email, user.id)

        # 4. Login automático — retorna tokens
        return self.auth_gateway.login(
            email=input.email,
            password=input.password,
        )
