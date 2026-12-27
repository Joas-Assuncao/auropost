"""ListSchedulesUseCase / GetScheduleUseCase — leitura de agendamentos."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from src.application.services.authorization import (
    assert_schedule_access,
    assert_workspace_access,
    require_user_id,
)
from src.application.usecases.schedule.serializers import (
    cover,
    enum_value,
    selected_image_url,
)
from src.infra.database.repositories.schedule_repository import ScheduleRepository
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable


@dataclass
class ListSchedulesInput:
    workspace_id: str
    account_id: str


@injectable
class ListSchedulesUseCase:
    def __init__(self, schedule_repository: ScheduleRepository, uow: UnitOfWork) -> None:
        self.repo = schedule_repository
        self.uow = uow

    def execute(self, input: ListSchedulesInput) -> list[dict]:
        user_id = require_user_id(input.account_id)
        workspace_id = uuid.UUID(input.workspace_id)
        with self.uow as session:
            assert_workspace_access(session, workspace_id, user_id)
            items = []
            for pub in self.repo.list_for_workspace(workspace_id):
                content = pub.content
                items.append(
                    {
                        "id": str(pub.id),
                        "content_id": str(content.id),
                        "content_title": content.title,
                        "caption_preview": content.caption[:120] if content.caption else "",
                        "thumbnail_url": selected_image_url(content),
                        "platform": pub.platform,
                        "scheduled_at": pub.scheduled_at.isoformat() if pub.scheduled_at else None,
                        "published_at": pub.published_at.isoformat() if pub.published_at else None,
                        "status": enum_value(pub.status),
                        **cover(content),
                    }
                )
            return items


@dataclass
class GetScheduleInput:
    schedule_id: str
    account_id: str


@injectable
class GetScheduleUseCase:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow

    def execute(self, input: GetScheduleInput) -> dict:
        user_id = require_user_id(input.account_id)
        with self.uow as session:
            publication, content, _workspace = assert_schedule_access(session, uuid.UUID(input.schedule_id), user_id)
            return {
                "id": str(publication.id),
                "content_id": str(content.id),
                "workspace_id": str(content.workspace_id),
                "content_title": content.title,
                "content_caption": content.caption,
                "content_status": enum_value(content.status),
                "thumbnail_url": selected_image_url(content),
                "platform": publication.platform,
                "scheduled_at": publication.scheduled_at.isoformat() if publication.scheduled_at else None,
                "published_at": publication.published_at.isoformat() if publication.published_at else None,
                "status": enum_value(publication.status),
                **cover(content),
            }
