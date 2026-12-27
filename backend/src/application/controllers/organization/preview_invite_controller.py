"""PreviewInviteController — GET /invites/{token} (público)."""

from __future__ import annotations

from pydantic import BaseModel

from src.application.contracts.controller import Response, SyncController
from src.application.usecases.organization.preview_invite_usecase import (
    PreviewInviteInput,
    PreviewInviteUseCase,
)
from src.kernel.di.injectable import injectable


class _Params(BaseModel):
    token: str


@injectable
class PreviewInviteController(SyncController):
    requires_auth = False
    params_schema = _Params

    def __init__(self, preview_invite_usecase: PreviewInviteUseCase) -> None:
        self.preview_invite_usecase = preview_invite_usecase

    def handle(self, body, params: _Params, query, account_id, _cookies=None) -> Response:
        data = self.preview_invite_usecase.execute(PreviewInviteInput(token=params.token))
        return Response(status_code=200, body=data)
