"""ListWorkspacesController — GET /workspaces (privado)."""

from __future__ import annotations

from src.application.contracts.controller import Response, SyncController
from src.application.usecases.workspace.list_usecase import (
    ListWorkspacesInput,
    ListWorkspacesUseCase,
)
from src.kernel.di.injectable import injectable


@injectable
class ListWorkspacesController(SyncController):
    requires_auth = True

    def __init__(self, list_workspaces_usecase: ListWorkspacesUseCase) -> None:
        self.list_workspaces_usecase = list_workspaces_usecase

    def handle(self, body, params, query, account_id, _cookies=None) -> Response:
        items = self.list_workspaces_usecase.execute(ListWorkspacesInput(account_id=account_id))
        return Response(
            status_code=200,
            body={
                "workspaces": [
                    {
                        "id": str(i.id),
                        "name": i.name,
                        "industry": i.industry,
                        "organization_id": str(i.organization_id),
                    }
                    for i in items
                ]
            },
        )
