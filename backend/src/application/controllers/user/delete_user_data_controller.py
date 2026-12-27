"""DeleteUserDataController — DELETE /user/data (privado)."""

from __future__ import annotations

from src.application.contracts.controller import Response, SyncController
from src.application.usecases.user.delete_user_data_usecase import (
    DeleteUserDataInput,
    DeleteUserDataUseCase,
)
from src.kernel.di.injectable import injectable


@injectable
class DeleteUserDataController(SyncController):
    requires_auth = True

    def __init__(self, delete_user_data_usecase: DeleteUserDataUseCase) -> None:
        self.delete_user_data_usecase = delete_user_data_usecase

    def handle(self, body, params, query, account_id, _cookies=None) -> Response:
        deleted_at = self.delete_user_data_usecase.execute(DeleteUserDataInput(account_id=account_id))
        return Response(status_code=200, body={"deleted": True, "deleted_at": deleted_at.isoformat()})
