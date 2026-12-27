"""
RegisterController — POST /auth/register (público).

Cria conta Cognito + User no banco + login automático.
Seta id_token e refresh_token como cookies httpOnly na resposta.
"""

from __future__ import annotations

from src.application.contracts.controller import Response, SyncController
from src.application.controllers.auth.schemas.register_schema import RegisterBody
from src.application.usecases.auth.register_usecase import (
    RegisterInput,
    RegisterUseCase,
)
from src.kernel.di.injectable import injectable
from src.main.utils.cookies import build_auth_cookies
from src.shared.config.app_config import AppConfig


@injectable
class RegisterController(SyncController):
    requires_auth = False
    body_schema = RegisterBody

    def __init__(self, register_usecase: RegisterUseCase, config: AppConfig) -> None:
        self.register_usecase = register_usecase
        self.config = config

    def handle(self, body: RegisterBody, params, query, account_id, _cookies=None) -> Response:
        result = self.register_usecase.execute(
            RegisterInput(
                email=body.email,
                password=body.password,
                name=body.name,
            )
        )
        cookies = build_auth_cookies(
            id_token=result.id_token,
            refresh_token=result.refresh_token,
            secure=self.config.app.cookie_secure,
        )
        return Response(
            status_code=201,
            body={"sub": result.sub, "email": result.email, "id_token": result.id_token},
            cookies=cookies,
        )
