"""ListCalendarController — GET /workspaces/{workspace_id}/calendar (privado)."""

from __future__ import annotations

from pydantic import BaseModel, Field

from src.application.contracts.controller import Response, SyncController
from src.application.usecases.calendar.list_calendar_usecase import (
    ListCalendarInput,
    ListCalendarUseCase,
)
from src.kernel.di.injectable import injectable


class _Params(BaseModel):
    workspace_id: str


class _Query(BaseModel):
    year: int = Field(ge=2020, le=2100)
    month: int = Field(ge=1, le=12)


@injectable
class ListCalendarController(SyncController):
    requires_auth = True
    params_schema = _Params
    query_schema = _Query

    def __init__(self, list_calendar_usecase: ListCalendarUseCase) -> None:
        self.list_calendar_usecase = list_calendar_usecase

    def handle(self, body, params: _Params, query: _Query, account_id, _cookies=None) -> Response:
        items = self.list_calendar_usecase.execute(
            ListCalendarInput(
                workspace_id=params.workspace_id,
                year=query.year,
                month=query.month,
                account_id=account_id,
            )
        )
        return Response(status_code=200, body={"items": items})
