"""RefreshController — POST /auth/refresh (público): troca o cookie refresh_token por novo id_token."""

from __future__ import annotations

from src.application.contracts.controller import Response, SyncController
from src.application.errors.http.unauthorized import Unauthorized
from src.application.usecases.auth.refresh_session_usecase import (
    RefreshSessionInput,
    RefreshSessionUseCase,
)
from src.kernel.di.injectable import injectable
from src.main.utils.cookies import (
    ID_TOKEN_COOKIE,
    REFRESH_TOKEN_COOKIE,
    build_auth_cookies,
    samesite_for,
)
from src.shared.config.app_config import AppConfig


@injectable
class RefreshController(SyncController):
    requires_auth = False

    def __init__(self, refresh_session_usecase: RefreshSessionUseCase, config: AppConfig) -> None:
        self.usecase = refresh_session_usecase
        self.config = config

    def handle(self, body, params, query, account_id, cookies=None) -> Response:
        cookies = cookies or {}
        refresh_token = cookies.get(REFRESH_TOKEN_COOKIE)
        if not refresh_token:
            raise Unauthorized("No refresh token")

        auth_header = self.request.headers.get("authorization", "")
        expired_id_token = auth_header[7:] if auth_header.startswith("Bearer ") else ""
        if not expired_id_token:
            expired_id_token = cookies.get(ID_TOKEN_COOKIE, "")
        if not expired_id_token:
            raise Unauthorized("No id token provided")

        result = self.usecase.execute(
            RefreshSessionInput(refresh_token=refresh_token, expired_id_token=expired_id_token)
        )
        secure = self.config.app.cookie_secure
        return Response(
            status_code=200,
            body={"id_token": result.id_token, "expires_in": result.expires_in},
            cookies=build_auth_cookies(
                id_token=result.id_token,
                refresh_token=result.refresh_token,
                secure=secure,
                samesite=samesite_for(secure),
            ),
        )
