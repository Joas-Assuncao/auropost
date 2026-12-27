"""CreateIdeaUseCase — POST /ideas."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field

from src.application.services.authorization import (
    assert_workspace_access,
    require_user_id,
)
from src.application.usecases.idea.get_idea_usecase import _idea_to_dict
from src.infra.database.models.legacy.idea import Idea, IdeaStatus
from src.infra.database.repositories.idea_repository import IdeaRepository
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable


@dataclass
class CreateIdeaInput:
    workspace_id: str
    account_id: str
    title: str
    description: str
    priority: str
    channel_suggestions: list[str] = field(default_factory=list)
    reference_url: str | None = None


@injectable
class CreateIdeaUseCase:
    def __init__(self, idea_repository: IdeaRepository, uow: UnitOfWork) -> None:
        self.repo = idea_repository
        self.uow = uow

    def execute(self, input: CreateIdeaInput) -> dict:
        user_id = require_user_id(input.account_id)
        workspace_id = uuid.UUID(input.workspace_id)
        with self.uow as session:
            assert_workspace_access(session, workspace_id, user_id)
            idea = self.repo.add(
                Idea(
                    id=uuid.uuid4(),
                    workspace_id=workspace_id,
                    created_by=user_id,
                    title=input.title,
                    description=input.description,
                    status=IdeaStatus.suggested.value,
                    priority=input.priority,
                    channel_suggestions=input.channel_suggestions or [],
                    reference_url=input.reference_url,
                )
            )
            return _idea_to_dict(idea)
