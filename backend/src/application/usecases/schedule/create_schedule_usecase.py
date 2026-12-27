"""CreateScheduleUseCase — POST /workspaces/{workspace_id}/schedules (cria em pending_approval)."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import datetime

from src.application.errors.application.conflict import Conflict
from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.errors.application.unprocessable import Unprocessable
from src.application.services.authorization import (
    assert_workspace_access,
    require_user_id,
)
from src.application.services.schedule_creation import (
    ScheduleCreationError,
    create_pending_schedule,
)
from src.application.usecases.schedule.serializers import publication_to_dict
from src.infra.database.repositories.schedule_repository import ScheduleRepository
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable


@dataclass
class CreateScheduleInput:
    workspace_id: str
    account_id: str
    content_id: str
    platform: str
    scheduled_at: datetime


@injectable
class CreateScheduleUseCase:
    def __init__(self, schedule_repository: ScheduleRepository, uow: UnitOfWork) -> None:
        self.repo = schedule_repository
        self.uow = uow

    def execute(self, input: CreateScheduleInput) -> dict:
        user_id = require_user_id(input.account_id)
        workspace_id = uuid.UUID(input.workspace_id)
        with self.uow as session:
            assert_workspace_access(session, workspace_id, user_id)
            content = self.repo.find_content_in_workspace(uuid.UUID(input.content_id), workspace_id)
            if content is None:
                raise ResourceNotFound("content not found")
            try:
                publication = create_pending_schedule(session, content, workspace_id, input.platform, input.scheduled_at)
            except ScheduleCreationError as exc:
                raise (Conflict(exc.detail) if exc.status_code == 409 else Unprocessable(exc.detail)) from exc
            return publication_to_dict(self.repo.refresh(publication))
