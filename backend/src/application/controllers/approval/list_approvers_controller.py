"""ListApproversController — GET /schedules/{schedule_id}/approvers (privado)."""

from __future__ import annotations

from pydantic import BaseModel

from src.application.contracts.controller import Response, SyncController
from src.application.usecases.approval.list_approvers_usecase import (
    ListApproversInput,
    ListApproversUseCase,
)
from src.kernel.di.injectable import injectable


class _Params(BaseModel):
    schedule_id: str


@injectable
class ListApproversController(SyncController):
    requires_auth = True
    params_schema = _Params

    def __init__(self, list_approvers_usecase: ListApproversUseCase) -> None:
        self.list_approvers_usecase = list_approvers_usecase

    def handle(self, body, params: _Params, query, account_id, _cookies=None) -> Response:
        rows = self.list_approvers_usecase.execute(
            ListApproversInput(schedule_id=params.schedule_id, account_id=account_id)
        )
        return Response(status_code=200, body={"approvers": rows})
