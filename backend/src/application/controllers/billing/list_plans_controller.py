"""ListPlansController — GET /billing/plans (público)."""

from __future__ import annotations

from src.application.contracts.controller import Response, SyncController
from src.application.usecases.billing.list_plans_usecase import ListPlansUseCase
from src.kernel.di.injectable import injectable


@injectable
class ListPlansController(SyncController):
    requires_auth = False

    def __init__(self, list_plans_usecase: ListPlansUseCase) -> None:
        self.list_plans_usecase = list_plans_usecase

    def handle(self, body, params, query, account_id, _cookies=None) -> Response:
        plans = self.list_plans_usecase.execute()
        return Response(status_code=200, body={"plans": plans})
