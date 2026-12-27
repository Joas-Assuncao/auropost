"""LogoutController — POST /auth/logout (público): limpa os cookies de sessão."""

from __future__ import annotations

from src.application.contracts.controller import Response, SyncController
from src.kernel.di.injectable import injectable
from src.main.utils.cookies import clear_auth_cookies, samesite_for
from src.shared.config.app_config import AppConfig


@injectable
class LogoutController(SyncController):
    requires_auth = False

    def __init__(self, config: AppConfig) -> None:
        self.config = config

    def handle(self, body, params, query, account_id, _cookies=None) -> Response:
        secure = self.config.app.cookie_secure
        return Response(
            status_code=200,
            body={"message": "Logged out successfully"},
            cookies=clear_auth_cookies(secure=secure, samesite=samesite_for(secure)),
        )
