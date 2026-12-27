"""
MeUseCase — retorna dados do usuário autenticado.

account_id é o custom:db_user_id injetado pelo API Gateway JWT authorizer.
Fallback: se account_id for o sub do Cognito, busca por cognito_sub.
"""

from __future__ import annotations

from dataclasses import dataclass

from src.application.entities.user import User
from src.application.errors.application.resource_not_found import ResourceNotFound
from src.infra.database.repositories.user_repository import UserRepository
from src.kernel.di.injectable import injectable


@dataclass
class MeInput:
    account_id: str
    email: str | None = None


@injectable
class MeUseCase:
    def __init__(self, user_repository: UserRepository) -> None:
        self.user_repository = user_repository

    async def execute(self, input: MeInput) -> User:
        # Tenta por DB id primeiro (custom:db_user_id claim)
        try:
            return self.user_repository.find_by_id(input.account_id)
        except (ResourceNotFound, Exception):
            pass

        # Fallback: sub do Cognito
        user = self.user_repository.find_by_cognito_sub(input.account_id)
        if user is not None:
            return user

        # Último fallback: email (conta antiga vinculada a um cognito_sub
        # diferente do sub federado atual — ver auth_google_callback)
        if input.email:
            user = self.user_repository.find_by_email(input.email)
            if user is not None:
                return user

        raise ResourceNotFound(f"User not found for account_id={input.account_id!r}")
