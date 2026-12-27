"""RefreshSessionUseCase — renova o id_token a partir do refresh_token (cookie)."""

from __future__ import annotations

from dataclasses import dataclass

from src.infra.gateways.auth_gateway import AuthGateway, RefreshResult
from src.kernel.di.injectable import injectable


@dataclass
class RefreshSessionInput:
    refresh_token: str
    expired_id_token: str


@injectable
class RefreshSessionUseCase:
    def __init__(self, auth_gateway: AuthGateway) -> None:
        self.auth_gateway = auth_gateway

    def execute(self, input: RefreshSessionInput) -> RefreshResult:
        return self.auth_gateway.refresh(input.refresh_token, input.expired_id_token)
