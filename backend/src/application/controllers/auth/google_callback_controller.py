"""GoogleCallbackController — GET /auth/google/callback (público): cookies + redirect ao frontend."""

from __future__ import annotations

import urllib.parse

from pydantic import BaseModel

from src.application.contracts.controller import Response, SyncController
from src.application.usecases.auth.google_callback_usecase import (
    GoogleCallbackInput,
    GoogleCallbackUseCase,
)
from src.infra.gateways.auth.origin_state import pick_frontend_url
from src.kernel.di.injectable import injectable
from src.main.utils.cookies import build_auth_cookies, samesite_for
from src.shared.config.app_config import AppConfig


class _Query(BaseModel):
    code: str
    state: str | None = None


@injectable
class GoogleCallbackController(SyncController):
    requires_auth = False
    query_schema = _Query

    def __init__(self, google_callback_usecase: GoogleCallbackUseCase, config: AppConfig) -> None:
        self.usecase = google_callback_usecase
        self.config = config

    def handle(self, body, params, query: _Query, account_id, _cookies=None) -> Response:
        result = self.usecase.execute(GoogleCallbackInput(code=query.code, state=query.state))
        target = pick_frontend_url(result.origin, self.config.app.frontend_urls)
        fragment = urllib.parse.urlencode({"id_token": result.id_token})
        secure = self.config.app.cookie_secure
        return Response.redirect(
            f"{target.rstrip('/')}/auth/callback#{fragment}",
            status_code=307,
            cookies=build_auth_cookies(
                id_token=result.id_token,
                refresh_token=result.refresh_token,
                secure=secure,
                samesite=samesite_for(secure),
            ),
        )
