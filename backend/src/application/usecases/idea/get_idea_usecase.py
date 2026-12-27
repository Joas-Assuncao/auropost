"""GetIdeaUseCase — busca idea com reference_files."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.services.authorization import (
    assert_workspace_access,
    require_user_id,
)
from src.infra.database.repositories.idea_repository import IdeaRepository
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable


@dataclass
class GetIdeaInput:
    idea_id: str
    account_id: str


def _idea_to_dict(idea) -> dict:
    return {
        "id": str(idea.id),
        "workspace_id": str(idea.workspace_id),
        "created_by": str(idea.created_by) if idea.created_by else None,
        "title": idea.title,
        "description": idea.description,
        "status": idea.status,
        "priority": idea.priority,
        "channel_suggestions": idea.channel_suggestions or [],
        "reference_url": idea.reference_url,
        "created_at": idea.created_at.isoformat() if idea.created_at else None,
        "updated_at": idea.updated_at.isoformat() if idea.updated_at else None,
        "reference_files": [
            {
                "id": str(rf.id),
                "idea_id": str(rf.idea_id),
                "file_name": rf.file_name,
                "file_type": rf.file_type,
                "file_size": rf.file_size,
                "s3_key": rf.s3_key,
                "s3_bucket": rf.s3_bucket,
                "created_at": rf.created_at.isoformat() if rf.created_at else None,
            }
            for rf in idea.reference_files
        ],
    }


@injectable
class GetIdeaUseCase:
    def __init__(self, idea_repository: IdeaRepository, uow: UnitOfWork) -> None:
        self.repo = idea_repository
        self.uow = uow

    def execute(self, input: GetIdeaInput) -> dict:
        user_id = require_user_id(input.account_id)
        idea_id = uuid.UUID(input.idea_id)
        with self.uow as session:
            idea = self.repo.find_by_id(idea_id)
            if idea is None:
                raise ResourceNotFound("idea not found")
            assert_workspace_access(session, idea.workspace_id, user_id)
            return _idea_to_dict(idea)
