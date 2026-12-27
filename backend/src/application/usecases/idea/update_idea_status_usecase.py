"""UpdateIdeaStatusUseCase — PATCH /ideas/{idea_id}/status (máquina de estados)."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.errors.http.bad_request import BadRequest
from src.application.services.authorization import (
    assert_workspace_access,
    require_user_id,
)
from src.application.usecases.idea.get_idea_usecase import _idea_to_dict
from src.infra.database.models.legacy.idea import VALID_STATUS_TRANSITIONS, IdeaStatus
from src.infra.database.repositories.idea_repository import IdeaRepository
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable


@dataclass
class UpdateIdeaStatusInput:
    idea_id: str
    account_id: str
    status: str


@injectable
class UpdateIdeaStatusUseCase:
    def __init__(self, idea_repository: IdeaRepository, uow: UnitOfWork) -> None:
        self.repo = idea_repository
        self.uow = uow

    def execute(self, input: UpdateIdeaStatusInput) -> dict:
        user_id = require_user_id(input.account_id)
        idea_id = uuid.UUID(input.idea_id)
        new_status = IdeaStatus(input.status)
        with self.uow as session:
            idea = self.repo.find_by_id(idea_id)
            if idea is None:
                raise ResourceNotFound("idea not found")
            assert_workspace_access(session, idea.workspace_id, user_id)

            current = IdeaStatus(idea.status)
            allowed = VALID_STATUS_TRANSITIONS.get(current, [])
            if new_status not in allowed:
                raise BadRequest(
                    f"invalid status transition from '{current.value}' to '{new_status.value}'. "
                    f"Allowed transitions: {[s.value for s in allowed]}"
                )

            idea.status = new_status.value
            return _idea_to_dict(self.repo.refresh(idea))
