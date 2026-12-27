"""DeleteUserDataUseCase — DELETE /user/data (LGPD; soft-delete do workspace)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime

from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.services.authorization import get_user_org_ids, require_user_id
from src.infra.database.repositories.user_data_repository import UserDataRepository
from src.infra.database.repositories.workspace_repository import WorkspaceRepository
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable


@dataclass
class DeleteUserDataInput:
    account_id: str


@injectable
class DeleteUserDataUseCase:
    def __init__(
        self,
        workspace_repository: WorkspaceRepository,
        user_data_repository: UserDataRepository,
        uow: UnitOfWork,
    ) -> None:
        self.workspaces = workspace_repository
        self.data = user_data_repository
        self.uow = uow

    def execute(self, input: DeleteUserDataInput) -> datetime:
        user_id = require_user_id(input.account_id)
        now = datetime.now(UTC)
        with self.uow as session:
            org_ids = get_user_org_ids(session, user_id)
            if not org_ids:
                raise ResourceNotFound("No data found")
            workspace = self.workspaces.first_for_organization(org_ids[0])
            if workspace is not None:
                self.data.soft_delete_workspace(workspace, now)
        return now
