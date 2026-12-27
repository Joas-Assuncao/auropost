"""ListIdeasUseCase — lista ideas filtradas."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from src.application.services.authorization import (
    assert_workspace_access,
    require_user_id,
)
from src.application.usecases.idea.get_idea_usecase import _idea_to_dict
from src.infra.database.repositories.idea_repository import IdeaRepository
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable


@dataclass
class ListIdeasInput:
    workspace_id: str
    account_id: str
    status: str | None = None
    priority: str | None = None
    channel: str | None = None
    search: str | None = None


@injectable
class ListIdeasUseCase:
    def __init__(self, idea_repository: IdeaRepository, uow: UnitOfWork) -> None:
        self.repo = idea_repository
        self.uow = uow

    def execute(self, input: ListIdeasInput) -> dict:
        user_id = require_user_id(input.account_id)
        ws_id = uuid.UUID(input.workspace_id)
        with self.uow as session:
            assert_workspace_access(session, ws_id, user_id)
            ideas = self.repo.list_filtered(
                ws_id,
                status=input.status,
                priority=input.priority,
                channel=input.channel,
                search=input.search,
            )
            items = [_idea_to_dict(i) for i in ideas]
            return {"ideas": items, "total": len(items)}
