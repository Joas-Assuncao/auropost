"""Controllers do domínio schedule (todos privados)."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from src.application.contracts.controller import Response, SyncController
from src.application.usecases.schedule.create_schedule_usecase import (
    CreateScheduleInput,
    CreateScheduleUseCase,
)
from src.application.usecases.schedule.mutate_schedule_usecases import (
    CancelScheduleUseCase,
    DecideScheduleInput,
    DecideScheduleUseCase,
    ReactivateScheduleUseCase,
    ScheduleActionInput,
    UpdateScheduleInput,
    UpdateScheduleUseCase,
)
from src.application.usecases.schedule.read_schedule_usecases import (
    GetScheduleInput,
    GetScheduleUseCase,
    ListSchedulesInput,
    ListSchedulesUseCase,
)
from src.kernel.di.injectable import injectable


class _WorkspaceParams(BaseModel):
    workspace_id: str


class _ScheduleParams(BaseModel):
    schedule_id: str


class CreateScheduleBody(BaseModel):
    content_id: str
    platform: str = Field(min_length=1, max_length=50)
    scheduled_at: datetime


class UpdateScheduleBody(BaseModel):
    platform: str | None = Field(default=None, min_length=1, max_length=50)
    scheduled_at: datetime | None = None


@injectable
class CreateScheduleController(SyncController):
    requires_auth = True
    params_schema = _WorkspaceParams
    body_schema = CreateScheduleBody

    def __init__(self, create_schedule_usecase: CreateScheduleUseCase) -> None:
        self.usecase = create_schedule_usecase

    def handle(self, body: CreateScheduleBody, params: _WorkspaceParams, query, account_id, _cookies=None) -> Response:
        data = self.usecase.execute(
            CreateScheduleInput(
                workspace_id=params.workspace_id,
                account_id=account_id,
                content_id=body.content_id,
                platform=body.platform,
                scheduled_at=body.scheduled_at,
            )
        )
        return Response(status_code=201, body=data)


@injectable
class ListSchedulesController(SyncController):
    requires_auth = True
    params_schema = _WorkspaceParams

    def __init__(self, list_schedules_usecase: ListSchedulesUseCase) -> None:
        self.usecase = list_schedules_usecase

    def handle(self, body, params: _WorkspaceParams, query, account_id, _cookies=None) -> Response:
        items = self.usecase.execute(ListSchedulesInput(workspace_id=params.workspace_id, account_id=account_id))
        return Response(status_code=200, body={"items": items})


@injectable
class GetScheduleController(SyncController):
    requires_auth = True
    params_schema = _ScheduleParams

    def __init__(self, get_schedule_usecase: GetScheduleUseCase) -> None:
        self.usecase = get_schedule_usecase

    def handle(self, body, params: _ScheduleParams, query, account_id, _cookies=None) -> Response:
        return Response(
            status_code=200,
            body=self.usecase.execute(GetScheduleInput(schedule_id=params.schedule_id, account_id=account_id)),
        )


@injectable
class UpdateScheduleController(SyncController):
    requires_auth = True
    params_schema = _ScheduleParams
    body_schema = UpdateScheduleBody

    def __init__(self, update_schedule_usecase: UpdateScheduleUseCase) -> None:
        self.usecase = update_schedule_usecase

    def handle(self, body: UpdateScheduleBody, params: _ScheduleParams, query, account_id, _cookies=None) -> Response:
        data = self.usecase.execute(
            UpdateScheduleInput(
                schedule_id=params.schedule_id,
                account_id=account_id,
                platform=body.platform,
                scheduled_at=body.scheduled_at,
            )
        )
        return Response(status_code=200, body=data)


@injectable
class ApproveScheduleController(SyncController):
    requires_auth = True
    params_schema = _ScheduleParams

    def __init__(self, decide_schedule_usecase: DecideScheduleUseCase) -> None:
        self.usecase = decide_schedule_usecase

    def handle(self, body, params: _ScheduleParams, query, account_id, _cookies=None) -> Response:
        data = self.usecase.execute(
            DecideScheduleInput(schedule_id=params.schedule_id, account_id=account_id, decision="approved")
        )
        return Response(status_code=200, body=data)


@injectable
class RejectScheduleController(SyncController):
    requires_auth = True
    params_schema = _ScheduleParams

    def __init__(self, decide_schedule_usecase: DecideScheduleUseCase) -> None:
        self.usecase = decide_schedule_usecase

    def handle(self, body, params: _ScheduleParams, query, account_id, _cookies=None) -> Response:
        data = self.usecase.execute(
            DecideScheduleInput(schedule_id=params.schedule_id, account_id=account_id, decision="rejected")
        )
        return Response(status_code=200, body=data)


@injectable
class CancelScheduleController(SyncController):
    requires_auth = True
    params_schema = _ScheduleParams

    def __init__(self, cancel_schedule_usecase: CancelScheduleUseCase) -> None:
        self.usecase = cancel_schedule_usecase

    def handle(self, body, params: _ScheduleParams, query, account_id, _cookies=None) -> Response:
        data = self.usecase.execute(ScheduleActionInput(schedule_id=params.schedule_id, account_id=account_id))
        return Response(status_code=200, body=data)


@injectable
class ReactivateScheduleController(SyncController):
    requires_auth = True
    params_schema = _ScheduleParams

    def __init__(self, reactivate_schedule_usecase: ReactivateScheduleUseCase) -> None:
        self.usecase = reactivate_schedule_usecase

    def handle(self, body, params: _ScheduleParams, query, account_id, _cookies=None) -> Response:
        data = self.usecase.execute(ScheduleActionInput(schedule_id=params.schedule_id, account_id=account_id))
        return Response(status_code=200, body=data)
