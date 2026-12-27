"""GetWorkspaceController — GET /workspaces/{workspaceId} (privado)."""

from __future__ import annotations

from pydantic import BaseModel

from src.application.contracts.controller import Response, SyncController
from src.application.usecases.workspace.get_workspace_usecase import (
    GetWorkspaceInput,
    GetWorkspaceUseCase,
)
from src.kernel.di.injectable import injectable


class _Params(BaseModel):
    workspaceId: str


@injectable
class GetWorkspaceController(SyncController):
    requires_auth = True
    params_schema = _Params

    def __init__(self, get_workspace_usecase: GetWorkspaceUseCase) -> None:
        self.get_workspace_usecase = get_workspace_usecase

    def handle(self, body, params: _Params, query, account_id, _cookies=None) -> Response:
        data = self.get_workspace_usecase.execute(
            GetWorkspaceInput(workspace_id=params.workspaceId, account_id=account_id)
        )
        return Response(status_code=200, body=data)
