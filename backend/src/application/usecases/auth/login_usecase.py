"""
LoginUseCase — autentica usuário via Cognito e retorna tokens.
"""

from __future__ import annotations

from dataclasses import dataclass

from src.infra.gateways.auth_gateway import AuthGateway, LoginResult
from src.kernel.di.injectable import injectable


@dataclass
class LoginInput:
    email: str
    password: str


@injectable
class LoginUseCase:
    def __init__(self, auth_gateway: AuthGateway) -> None:
        self.auth_gateway = auth_gateway

    def execute(self, input: LoginInput) -> LoginResult:
        return self.auth_gateway.login(
            email=input.email,
            password=input.password,
        )
