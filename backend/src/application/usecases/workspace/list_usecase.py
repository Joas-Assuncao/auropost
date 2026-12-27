"""ListWorkspacesUseCase — retorna workspaces do usuário."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from src.application.errors.application.resource_not_found import ResourceNotFound
from src.infra.database.repositories.user_repository import UserRepository
from src.infra.database.repositories.workspace_repository import WorkspaceRepository
from src.kernel.di.injectable import injectable


@dataclass
class WorkspaceItem:
    id: uuid.UUID
    name: str
    industry: str
    organization_id: uuid.UUID


@dataclass
class ListWorkspacesInput:
    account_id: str


@injectable
class ListWorkspacesUseCase:
    def __init__(
        self,
        user_repository: UserRepository,
        workspace_repository: WorkspaceRepository,
    ) -> None:
        self.user_repository = user_repository
        self.workspace_repository = workspace_repository

    def execute(self, input: ListWorkspacesInput) -> list[WorkspaceItem]:
        user = self._resolve_user(input.account_id)
        if user is None:
            return []
        workspaces = self.workspace_repository.list_by_user(uuid.UUID(user.id))
        return [
            WorkspaceItem(
                id=w.id,
                name=w.name,
                industry=w.industry,
                organization_id=w.organization_id,
            )
            for w in workspaces
        ]

    def _resolve_user(self, account_id: str):
        try:
            return self.user_repository.find_by_id(account_id)
        except (ResourceNotFound, Exception):
            return self.user_repository.find_by_cognito_sub(account_id)
