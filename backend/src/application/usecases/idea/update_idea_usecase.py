"""UpdateIdeaUseCase — PATCH /ideas/{idea_id}."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from typing import Any

from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.services.authorization import (
    assert_workspace_access,
    require_user_id,
)
from src.application.usecases.idea.get_idea_usecase import _idea_to_dict
from src.infra.database.repositories.idea_repository import IdeaRepository
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable

_UPDATABLE_FIELDS = ("title", "description", "priority", "channel_suggestions", "reference_url")


@dataclass
class UpdateIdeaInput:
    idea_id: str
    account_id: str
    changes: dict[str, Any]
    """Só os campos enviados com valor não-nulo (semântica do legacy)."""


@injectable
class UpdateIdeaUseCase:
    def __init__(self, idea_repository: IdeaRepository, uow: UnitOfWork) -> None:
        self.repo = idea_repository
        self.uow = uow

    def execute(self, input: UpdateIdeaInput) -> dict:
        user_id = require_user_id(input.account_id)
        idea_id = uuid.UUID(input.idea_id)
        with self.uow as session:
            idea = self.repo.find_by_id(idea_id)
            if idea is None:
                raise ResourceNotFound("idea not found")
            assert_workspace_access(session, idea.workspace_id, user_id)

            for field in _UPDATABLE_FIELDS:
                value = input.changes.get(field)
                if value is not None:
                    setattr(idea, field, value)

            return _idea_to_dict(self.repo.refresh(idea))
