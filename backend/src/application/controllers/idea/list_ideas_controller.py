"""ListIdeasController — GET /ideas (privado, com query params)."""

from __future__ import annotations

from pydantic import BaseModel

from src.application.contracts.controller import Response, SyncController
from src.application.usecases.idea.list_ideas_usecase import (
    ListIdeasInput,
    ListIdeasUseCase,
)
from src.kernel.di.injectable import injectable


class _Query(BaseModel):
    workspace_id: str
    status: str | None = None
    priority: str | None = None
    channel: str | None = None
    search: str | None = None


@injectable
class ListIdeasController(SyncController):
    requires_auth = True
    query_schema = _Query

    def __init__(self, list_ideas_usecase: ListIdeasUseCase) -> None:
        self.list_ideas_usecase = list_ideas_usecase

    def handle(self, body, params, query: _Query, account_id, _cookies=None) -> Response:
        data = self.list_ideas_usecase.execute(
            ListIdeasInput(
                workspace_id=query.workspace_id,
                account_id=account_id,
                status=query.status,
                priority=query.priority,
                channel=query.channel,
                search=query.search,
            )
        )
        return Response(status_code=200, body=data)
