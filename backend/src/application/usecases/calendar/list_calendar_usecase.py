"""ListCalendarUseCase — publications agendadas em um mês."""

from __future__ import annotations

import uuid
from calendar import monthrange
from dataclasses import dataclass
from datetime import UTC, datetime

from src.application.services.authorization import (
    assert_workspace_access,
    require_user_id,
)
from src.infra.database.repositories.calendar_repository import CalendarRepository
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable


@dataclass
class ListCalendarInput:
    workspace_id: str
    year: int
    month: int
    account_id: str


@injectable
class ListCalendarUseCase:
    def __init__(self, calendar_repository: CalendarRepository, uow: UnitOfWork) -> None:
        self.repo = calendar_repository
        self.uow = uow

    def execute(self, input: ListCalendarInput) -> list[dict]:
        user_id = require_user_id(input.account_id)
        ws_id = uuid.UUID(input.workspace_id)

        _, last_day = monthrange(input.year, input.month)
        start = datetime(input.year, input.month, 1, tzinfo=UTC)
        end = datetime(input.year, input.month, last_day, 23, 59, 59, tzinfo=UTC)

        with self.uow as session:
            assert_workspace_access(session, ws_id, user_id)
            publications = self.repo.list_publications_in_range(ws_id, start, end)

            items: list[dict] = []
            for pub in publications:
                content = pub.content
                selected = next((img for img in content.images if img.selected), None)
                if selected is None and content.images:
                    selected = content.images[0]
                items.append({
                    "publication_id": str(pub.id),
                    "content_id": str(content.id),
                    "title": content.title,
                    "image_url": selected.image_url if selected else None,
                    "scheduled_at": pub.scheduled_at.isoformat() if pub.scheduled_at else None,
                })
            return items
