"""GetPerformanceOverviewController — GET /workspaces/{workspace_id}/performance (privado)."""

from __future__ import annotations

from pydantic import BaseModel

from src.application.contracts.controller import Response, SyncController
from src.application.usecases.performance.get_overview_usecase import (
    GetPerformanceOverviewInput,
    GetPerformanceOverviewUseCase,
)
from src.kernel.di.injectable import injectable


class _Params(BaseModel):
    workspace_id: str


@injectable
class GetPerformanceOverviewController(SyncController):
    requires_auth = True
    params_schema = _Params

    def __init__(self, get_performance_overview_usecase: GetPerformanceOverviewUseCase) -> None:
        self.get_performance_overview_usecase = get_performance_overview_usecase

    def handle(self, body, params: _Params, query, account_id, _cookies=None) -> Response:
        result = self.get_performance_overview_usecase.execute(
            GetPerformanceOverviewInput(workspace_id=params.workspace_id, account_id=account_id)
        )
        return Response(status_code=200, body=result)
