"""ListApproversUseCase — lista approvers de uma schedule."""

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
class ListApproversInput:
    schedule_id: str
    account_id: str


@injectable
class ListApproversUseCase:
    def __init__(self, approval_repository: ApprovalRepository, uow: UnitOfWork) -> None:
        self.repo = approval_repository
        self.uow = uow

    def execute(self, input: ListApproversInput) -> list[dict]:
        user_id = require_user_id(input.account_id)
        sched_id = uuid.UUID(input.schedule_id)
        with self.uow as session:
            publication, _content, _ws = assert_schedule_access(session, sched_id, user_id)
            rows = self.repo.list_approvers(publication.id)
        return [
            {
                "id": str(ca.id),
                "user_id": str(ca.user_id),
                "user_name": u.name if u else "",
                "user_email": u.email if u else "",
                "position": ca.position,
                "assigned_at": ca.assigned_at.isoformat() if ca.assigned_at else None,
                "assigned_by": str(ca.assigned_by) if ca.assigned_by else None,
            }
            for (ca, u) in rows
        ]
