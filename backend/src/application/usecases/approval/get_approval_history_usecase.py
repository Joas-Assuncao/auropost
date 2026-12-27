"""GetApprovalHistoryUseCase — audit trail de approval de uma schedule."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from src.application.services.authorization import (
    assert_schedule_access,
    require_user_id,
)
from src.infra.database.repositories.approval_repository import ApprovalRepository
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable


@dataclass
class GetApprovalHistoryInput:
    schedule_id: str
    account_id: str


@injectable
class GetApprovalHistoryUseCase:
    def __init__(self, approval_repository: ApprovalRepository, uow: UnitOfWork) -> None:
        self.repo = approval_repository
        self.uow = uow

    def execute(self, input: GetApprovalHistoryInput) -> list[dict]:
        user_id = require_user_id(input.account_id)
        sched_id = uuid.UUID(input.schedule_id)
        with self.uow as session:
            publication, _content, _ws = assert_schedule_access(session, sched_id, user_id)
            rows = self.repo.list_events(publication.id)
        return [
            {
                "id": str(ev.id),
                "actor_type": ev.actor_type,
                "actor_user_id": str(ev.actor_user_id) if ev.actor_user_id else None,
                "actor_user_name": u.name if u else None,
                "actor_external_email": ev.actor_external_email,
                "actor_external_name": ev.actor_external_name,
                "event_type": ev.event_type,
                "note": ev.note,
                "created_at": ev.created_at.isoformat() if ev.created_at else None,
            }
            for (ev, u) in rows
        ]
