"""RevokeInviteController — DELETE /organizations/{org_id}/invites/{invite_id} (privado)."""

from __future__ import annotations

from pydantic import BaseModel

from src.application.contracts.controller import Response, SyncController
from src.application.usecases.organization.revoke_invite_usecase import (
    RevokeInviteInput,
    RevokeInviteUseCase,
)
from src.kernel.di.injectable import injectable


class _Params(BaseModel):
    org_id: str
    invite_id: str


@injectable
class RevokeInviteController(SyncController):
    requires_auth = True
    params_schema = _Params

    def __init__(self, revoke_invite_usecase: RevokeInviteUseCase) -> None:
        self.revoke_invite_usecase = revoke_invite_usecase

    def handle(self, body, params: _Params, query, account_id, _cookies=None) -> Response:
        self.revoke_invite_usecase.execute(
            RevokeInviteInput(org_id=params.org_id, invite_id=params.invite_id, account_id=account_id)
        )
        return Response(status_code=200, body={"ok": True})
