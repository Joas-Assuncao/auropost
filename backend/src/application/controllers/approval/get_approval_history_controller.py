"""GetApprovalHistoryController — GET /schedules/{schedule_id}/events (privado)."""

from __future__ import annotations

from pydantic import BaseModel

from src.application.contracts.controller import Response, SyncController
from src.application.usecases.approval.get_approval_history_usecase import (
    GetApprovalHistoryInput,
    GetApprovalHistoryUseCase,
)
from src.kernel.di.injectable import injectable


class _Params(BaseModel):
    schedule_id: str


@injectable
class GetApprovalHistoryController(SyncController):
    requires_auth = True
    params_schema = _Params

    def __init__(self, get_approval_history_usecase: GetApprovalHistoryUseCase) -> None:
        self.get_approval_history_usecase = get_approval_history_usecase

    def handle(self, body, params: _Params, query, account_id, _cookies=None) -> Response:
        rows = self.get_approval_history_usecase.execute(
            GetApprovalHistoryInput(schedule_id=params.schedule_id, account_id=account_id)
        )
        return Response(status_code=200, body={"events": rows})
