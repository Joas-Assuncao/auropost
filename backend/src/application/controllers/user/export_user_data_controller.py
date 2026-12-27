"""ExportUserDataController — GET /user/data-export (privado)."""

from __future__ import annotations

from src.application.contracts.controller import Response, SyncController
from src.application.usecases.user.export_user_data_usecase import (
    ExportUserDataInput,
    ExportUserDataUseCase,
)
from src.kernel.di.injectable import injectable


@injectable
class ExportUserDataController(SyncController):
    requires_auth = True

    def __init__(self, export_user_data_usecase: ExportUserDataUseCase) -> None:
        self.export_user_data_usecase = export_user_data_usecase

    def handle(self, body, params, query, account_id, _cookies=None) -> Response:
        data = self.export_user_data_usecase.execute(ExportUserDataInput(account_id=account_id))
        return Response(status_code=200, body=data)
