"""AcceptInviteController — POST /invites/{token}/accept (privado)."""

from __future__ import annotations

from pydantic import BaseModel

from src.application.contracts.controller import Response, SyncController
from src.application.usecases.organization.accept_invite_usecase import (
    AcceptInviteInput,
    AcceptInviteUseCase,
)
from src.kernel.di.injectable import injectable


class _Params(BaseModel):
    token: str


@injectable
class AcceptInviteController(SyncController):
    requires_auth = True
    params_schema = _Params

    def __init__(self, accept_invite_usecase: AcceptInviteUseCase) -> None:
        self.accept_invite_usecase = accept_invite_usecase

    def handle(self, body, params: _Params, query, account_id, _cookies=None) -> Response:
        result = self.accept_invite_usecase.execute(
            AcceptInviteInput(token=params.token, account_id=account_id)
        )
        return Response(
            status_code=200,
            body={"organization_id": str(result.organization_id), "role": result.role},
        )
