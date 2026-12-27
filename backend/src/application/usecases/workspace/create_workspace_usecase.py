"""CreateWorkspaceUseCase — POST /workspaces."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from src.application.errors.application.conflict import Conflict
from src.application.errors.http.bad_request import BadRequest
from src.application.services.authorization import get_user_org_ids, require_user_id
from src.infra.database.repositories.workspace_repository import WorkspaceRepository
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable


@dataclass
class CreateWorkspaceInput:
    name: str
    industry: str
    account_id: str


@dataclass
class WorkspaceSummary:
    id: uuid.UUID
    name: str
    industry: str
    organization_id: uuid.UUID


@injectable
class CreateWorkspaceUseCase:
    def __init__(self, workspace_repository: WorkspaceRepository, uow: UnitOfWork) -> None:
        self.repo = workspace_repository
        self.uow = uow

    def execute(self, input: CreateWorkspaceInput) -> WorkspaceSummary:
        user_id = require_user_id(input.account_id)
        with self.uow as session:
            org_ids = get_user_org_ids(session, user_id)
            if not org_ids:
                raise BadRequest("user has no organization")
            if len(org_ids) > 1:
                raise Conflict("multiple organizations not supported yet")

            workspace = self.repo.create(org_ids[0], input.name, input.industry)
            return WorkspaceSummary(
                id=workspace.id,
                name=workspace.name,
                industry=workspace.industry,
                organization_id=workspace.organization_id,
            )
