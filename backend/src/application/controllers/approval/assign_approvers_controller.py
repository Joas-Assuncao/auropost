"""AssignApproversController — POST /schedules/{schedule_id}/approvers (privado)."""

from __future__ import annotations

from pydantic import BaseModel

from src.application.contracts.controller import Response, SyncController
from src.application.controllers.approval.schemas.assign_approvers_body import (
    AssignApproversBody,
)
from src.application.usecases.approval.assign_approvers_usecase import (
    AssignApproversInput,
    AssignApproversUseCase,
)
from src.kernel.di.injectable import injectable


class _Params(BaseModel):
    schedule_id: str


@injectable
class AssignApproversController(SyncController):
    requires_auth = True
    body_schema = AssignApproversBody
    params_schema = _Params

    def __init__(self, assign_approvers_usecase: AssignApproversUseCase) -> None:
        self.usecase = assign_approvers_usecase

    def handle(self, body: AssignApproversBody, params: _Params, query, account_id, _cookies=None) -> Response:
        approvers = self.usecase.execute(
            AssignApproversInput(
                schedule_id=params.schedule_id,
                account_id=account_id,
                user_ids=[str(u) for u in body.user_ids],
            )
        )
        return Response(status_code=200, body={"approvers": approvers})
