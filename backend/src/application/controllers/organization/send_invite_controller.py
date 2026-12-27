"""SendInviteController — POST /organizations/{org_id}/invites (privado)."""

from __future__ import annotations

from pydantic import BaseModel

from src.application.contracts.controller import Response, SyncController
from src.application.controllers.organization.schemas.send_invite_body import (
    SendInviteBody,
)
from src.application.usecases.organization.send_invite_usecase import (
    SendInviteInput,
    SendInviteUseCase,
)
from src.kernel.di.injectable import injectable


class _Params(BaseModel):
    org_id: str


@injectable
class SendInviteController(SyncController):
    requires_auth = True
    body_schema = SendInviteBody
    params_schema = _Params

    def __init__(self, send_invite_usecase: SendInviteUseCase) -> None:
        self.send_invite_usecase = send_invite_usecase

    def handle(self, body: SendInviteBody, params: _Params, query, account_id, _cookies=None) -> Response:
        result = self.send_invite_usecase.execute(
            SendInviteInput(org_id=params.org_id, email=str(body.email), account_id=account_id)
        )
        return Response(
            status_code=201,
            body={
                "id": str(result.id),
                "email": result.email,
                "role": result.role,
                "expires_at": result.expires_at.isoformat(),
            },
        )
