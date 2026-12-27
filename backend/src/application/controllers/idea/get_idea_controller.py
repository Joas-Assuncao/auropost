"""GetIdeaController — GET /ideas/{idea_id} (privado)."""

from __future__ import annotations

from pydantic import BaseModel

from src.application.contracts.controller import Response, SyncController
from src.application.usecases.idea.get_idea_usecase import GetIdeaInput, GetIdeaUseCase
from src.kernel.di.injectable import injectable


class _Params(BaseModel):
    idea_id: str


@injectable
class GetIdeaController(SyncController):
    requires_auth = True
    params_schema = _Params

    def __init__(self, get_idea_usecase: GetIdeaUseCase) -> None:
        self.get_idea_usecase = get_idea_usecase

    def handle(self, body, params: _Params, query, account_id, _cookies=None) -> Response:
        data = self.get_idea_usecase.execute(
            GetIdeaInput(idea_id=params.idea_id, account_id=account_id)
        )
        return Response(status_code=200, body=data)
