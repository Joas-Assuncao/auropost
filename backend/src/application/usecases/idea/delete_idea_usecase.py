"""DeleteIdeaUseCase — DELETE /ideas/{idea_id} (apaga arquivos de referência no S3)."""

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
from src.shared.config.env import IDEA_REFERENCES_BUCKET


@dataclass
class DeleteIdeaInput:
    idea_id: str
    account_id: str


@injectable
class DeleteIdeaUseCase:
    def __init__(self, idea_repository: IdeaRepository, uow: UnitOfWork) -> None:
        self.repo = idea_repository
        self.uow = uow

    def execute(self, input: DeleteIdeaInput) -> None:
        user_id = require_user_id(input.account_id)
        idea_id = uuid.UUID(input.idea_id)
        with self.uow as session:
            idea = self.repo.find_by_id(idea_id)
            if idea is None:
                raise ResourceNotFound("idea not found")
            assert_workspace_access(session, idea.workspace_id, user_id)

            keys = [rf.s3_key for rf in self.repo.list_reference_files(idea_id)]
            if keys:
                from src.infra.gateways.storage.s3_object_store import (
                    delete_objects,  # noqa: PLC0415
                )

                delete_objects(IDEA_REFERENCES_BUCKET, keys)

            self.repo.delete(idea)
