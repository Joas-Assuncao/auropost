"""CreateWorkspaceController — POST /workspaces (privado)."""

from __future__ import annotations

from src.application.contracts.controller import Response, SyncController
from src.application.controllers.workspace.schemas.workspace_bodies import (
    CreateWorkspaceBody,
)
from src.application.usecases.workspace.create_workspace_usecase import (
    CreateWorkspaceInput,
    CreateWorkspaceUseCase,
)
from src.kernel.di.injectable import injectable


@injectable
class CreateWorkspaceController(SyncController):
    requires_auth = True
    body_schema = CreateWorkspaceBody

    def __init__(self, create_workspace_usecase: CreateWorkspaceUseCase) -> None:
        self.create_workspace_usecase = create_workspace_usecase

    def handle(self, body: CreateWorkspaceBody, params, query, account_id, _cookies=None) -> Response:
        ws = self.create_workspace_usecase.execute(
            CreateWorkspaceInput(name=body.name, industry=body.industry, account_id=account_id)
        )
        return Response(
            status_code=201,
            body={
                "id": str(ws.id),
                "name": ws.name,
                "industry": ws.industry,
                "organization_id": str(ws.organization_id),
            },
        )
