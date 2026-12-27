"""ListMembersController — GET /organizations/{org_id}/members (privado)."""

from __future__ import annotations

from pydantic import BaseModel

from src.application.contracts.controller import Response, SyncController
from src.application.usecases.organization.list_members_usecase import (
    ListMembersInput,
    ListOrganizationMembersUseCase,
)
from src.kernel.di.injectable import injectable


class _Params(BaseModel):
    org_id: str


@injectable
class ListMembersController(SyncController):
    requires_auth = True
    params_schema = _Params

    def __init__(self, list_members_usecase: ListOrganizationMembersUseCase) -> None:
        self.list_members_usecase = list_members_usecase

    def handle(self, body, params: _Params, query, account_id, _cookies=None) -> Response:
        members = self.list_members_usecase.execute(
            ListMembersInput(org_id=params.org_id, account_id=account_id)
        )
        return Response(status_code=200, body={"members": members})
