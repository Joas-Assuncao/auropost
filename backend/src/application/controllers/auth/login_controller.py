"""
LoginController — POST /auth/login (público).

Autentica via Cognito e retorna sub + email via body JSON.
Seta id_token e refresh_token como cookies httpOnly.
"""

from __future__ import annotations

from src.application.contracts.controller import Response, SyncController
from src.application.controllers.auth.schemas.login_schema import LoginBody
from src.application.usecases.auth.login_usecase import LoginInput, LoginUseCase
from src.kernel.di.injectable import injectable
from src.main.utils.cookies import build_auth_cookies
from src.shared.config.app_config import AppConfig


@injectable
class LoginController(SyncController):
    requires_auth = False
    body_schema = LoginBody

    def __init__(self, login_usecase: LoginUseCase, config: AppConfig) -> None:
        self.login_usecase = login_usecase
        self.config = config

    def handle(self, body: LoginBody, params, query, account_id, _cookies=None) -> Response:
        result = self.login_usecase.execute(
            LoginInput(email=body.email, password=body.password)
        )
        cookies = build_auth_cookies(
            id_token=result.id_token,
            refresh_token=result.refresh_token,
            secure=self.config.app.cookie_secure,
        )
        return Response(
            status_code=200,
            body={"sub": result.sub, "email": result.email, "id_token": result.id_token},
            cookies=cookies,
        )
