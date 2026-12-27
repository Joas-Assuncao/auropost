"""GoogleAuthController — GET /auth/google (público): redireciona ao Hosted UI do Cognito."""

from __future__ import annotations

from pydantic import BaseModel

from src.application.contracts.controller import Response, SyncController
from src.application.usecases.auth.google_auth_url_usecase import (
    GoogleAuthUrlInput,
    GoogleAuthUrlUseCase,
)
from src.kernel.di.injectable import injectable


class _Query(BaseModel):
    origin: str | None = None


@injectable
class GoogleAuthController(SyncController):
    requires_auth = False
    query_schema = _Query

    def __init__(self, google_auth_url_usecase: GoogleAuthUrlUseCase) -> None:
        self.usecase = google_auth_url_usecase

    def handle(self, body, params, query: _Query, account_id, _cookies=None) -> Response:
        url = self.usecase.execute(GoogleAuthUrlInput(origin=query.origin))
        return Response.redirect(url, status_code=307)
