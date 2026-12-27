"""ViewExternalLinkController — GET /external/approval/{token} (público)."""

from __future__ import annotations

from pydantic import BaseModel

from src.application.contracts.controller import Response, SyncController
from src.application.usecases.external_link.view_external_link_usecase import (
    ViewExternalLinkInput,
    ViewExternalLinkUseCase,
)
from src.kernel.di.injectable import injectable


class _Params(BaseModel):
    token: str


@injectable
class ViewExternalLinkController(SyncController):
    requires_auth = False
    params_schema = _Params

    def __init__(self, view_external_link_usecase: ViewExternalLinkUseCase) -> None:
        self.view_external_link_usecase = view_external_link_usecase

    def handle(self, body, params: _Params, query, account_id, _cookies=None) -> Response:
        data = self.view_external_link_usecase.execute(ViewExternalLinkInput(token=params.token))
        return Response(status_code=200, body=data)
