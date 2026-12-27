"""ListInvitesController — GET /organizations/{org_id}/invites (privado)."""

from __future__ import annotations

from pydantic import BaseModel

from src.application.contracts.controller import Response, SyncController
from src.application.usecases.organization.list_invites_usecase import (
    ListInvitesInput,
    ListInvitesUseCase,
)
from src.kernel.di.injectable import injectable


class _Params(BaseModel):
    org_id: str


@injectable
class ListInvitesController(SyncController):
    requires_auth = True
    params_schema = _Params

    def __init__(self, list_invites_usecase: ListInvitesUseCase) -> None:
        self.list_invites_usecase = list_invites_usecase

    def handle(self, body, params: _Params, query, account_id, _cookies=None) -> Response:
        invites = self.list_invites_usecase.execute(
            ListInvitesInput(org_id=params.org_id, account_id=account_id)
        )
        return Response(status_code=200, body={"invites": invites})
