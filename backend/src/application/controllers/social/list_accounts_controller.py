"""ListSocialAccountsController — GET /workspaces/{workspace_id}/integrations (privado)."""

from __future__ import annotations

from pydantic import BaseModel

from src.application.contracts.controller import Response, SyncController
from src.application.usecases.social.list_accounts_usecase import (
    ListSocialAccountsInput,
    ListSocialAccountsUseCase,
)
from src.kernel.di.injectable import injectable


class _Params(BaseModel):
    workspace_id: str


@injectable
class ListSocialAccountsController(SyncController):
    requires_auth = True
    params_schema = _Params

    def __init__(self, list_social_accounts_usecase: ListSocialAccountsUseCase) -> None:
        self.list_social_accounts_usecase = list_social_accounts_usecase

    def handle(self, body, params: _Params, query, account_id, _cookies=None) -> Response:
        rows = self.list_social_accounts_usecase.execute(
            ListSocialAccountsInput(workspace_id=params.workspace_id, account_id=account_id)
        )
        return Response(status_code=200, body={"accounts": rows})
