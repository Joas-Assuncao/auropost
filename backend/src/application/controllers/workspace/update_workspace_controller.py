"""UpdateWorkspaceController — PATCH /workspaces/{workspaceId} (privado)."""

from __future__ import annotations

from pydantic import BaseModel

from src.application.contracts.controller import Response, SyncController
from src.application.controllers.workspace.schemas.workspace_bodies import (
    UpdateWorkspaceBody,
)
from src.application.usecases.workspace.update_workspace_usecase import (
    UpdateWorkspaceInput,
    UpdateWorkspaceUseCase,
)
from src.kernel.di.injectable import injectable


class _Params(BaseModel):
    workspaceId: str


@injectable
class UpdateWorkspaceController(SyncController):
    requires_auth = True
    body_schema = UpdateWorkspaceBody
    params_schema = _Params

    def __init__(self, update_workspace_usecase: UpdateWorkspaceUseCase) -> None:
        self.update_workspace_usecase = update_workspace_usecase

    def handle(self, body: UpdateWorkspaceBody, params: _Params, query, account_id, _cookies=None) -> Response:
        ws = self.update_workspace_usecase.execute(
            UpdateWorkspaceInput(
                workspace_id=params.workspaceId,
                account_id=account_id,
                changes=body.model_dump(exclude_unset=True),
            )
        )
        return Response(
            status_code=200,
            body={
                "id": str(ws.id),
                "name": ws.name,
                "industry": ws.industry,
                "organization_id": str(ws.organization_id),
            },
        )
