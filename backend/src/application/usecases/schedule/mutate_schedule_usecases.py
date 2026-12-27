"""Mutações de agendamento — update, cancel (DELETE), reactivate, approve/reject."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import datetime

from src.application.errors.application.conflict import Conflict
from src.application.errors.application.unprocessable import Unprocessable
from src.application.services.approval_eligibility import can_approve
from src.application.services.authorization import (
    assert_schedule_access,
    require_user_id,
)
from src.application.services.content.formats import can_publish_to
from src.application.usecases.schedule.serializers import (
    enum_value,
    publication_to_dict,
)
from src.infra.database.models.legacy.content import (
    ApprovalEvent,
    ContentStatus,
    PublicationStatus,
)
from src.infra.database.repositories.schedule_repository import ScheduleRepository
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable
from src.shared.config.env import FRONTEND_URL

_EDITABLE_STATUSES = {PublicationStatus.pending_approval, PublicationStatus.scheduled}
_NON_CANCELABLE = {PublicationStatus.published, PublicationStatus.canceled}
_REACTIVABLE = {PublicationStatus.canceled, PublicationStatus.failed}


def _scheduler():
    from src.infra.gateways.scheduler.factory import get_scheduler  # noqa: PLC0415

    return get_scheduler()


@dataclass
class UpdateScheduleInput:
    schedule_id: str
    account_id: str
    platform: str | None = None
    scheduled_at: datetime | None = None


@injectable
class UpdateScheduleUseCase:
    def __init__(self, schedule_repository: ScheduleRepository, uow: UnitOfWork) -> None:
        self.repo = schedule_repository
        self.uow = uow

    def execute(self, input: UpdateScheduleInput) -> dict:
        user_id = require_user_id(input.account_id)
        if input.platform is None and input.scheduled_at is None:
            raise Unprocessable("no fields to update")
        with self.uow as session:
            publication, content, _workspace = assert_schedule_access(session, uuid.UUID(input.schedule_id), user_id)
            if publication.status not in _EDITABLE_STATUSES:
                raise Conflict(f"schedule cannot be edited from status '{publication.status}'")
            if input.platform is not None and not can_publish_to(content.content_type, input.platform):
                raise Unprocessable(
                    f"content_type '{content.content_type}' cannot be published to '{input.platform}'"
                )

            old_status = publication.status
            if input.platform is not None:
                publication.platform = input.platform
            if input.scheduled_at is not None:
                publication.scheduled_at = input.scheduled_at
            self.repo.refresh(publication)

            if old_status == PublicationStatus.scheduled:
                scheduler = _scheduler()
                scheduler.delete_schedule(publication.id)
                scheduler.create_schedule(
                    publication_id=publication.id, platform=publication.platform, scheduled_at=publication.scheduled_at
                )
            return publication_to_dict(publication)


@dataclass
class ScheduleActionInput:
    schedule_id: str
    account_id: str


@injectable
class CancelScheduleUseCase:
    def __init__(self, schedule_repository: ScheduleRepository, uow: UnitOfWork) -> None:
        self.repo = schedule_repository
        self.uow = uow

    def execute(self, input: ScheduleActionInput) -> dict:
        user_id = require_user_id(input.account_id)
        with self.uow as session:
            publication, _content, _workspace = assert_schedule_access(session, uuid.UUID(input.schedule_id), user_id)
            if publication.status in _NON_CANCELABLE:
                raise Conflict(f"schedule cannot be canceled from status '{publication.status}'")
            publication.status = PublicationStatus.canceled
            self.repo.refresh(publication)
            return {"id": str(publication.id), "status": enum_value(publication.status)}


@injectable
class ReactivateScheduleUseCase:
    def __init__(self, schedule_repository: ScheduleRepository, uow: UnitOfWork) -> None:
        self.repo = schedule_repository
        self.uow = uow

    def execute(self, input: ScheduleActionInput) -> dict:
        user_id = require_user_id(input.account_id)
        with self.uow as session:
            publication, _content, _workspace = assert_schedule_access(session, uuid.UUID(input.schedule_id), user_id)
            if publication.status not in _REACTIVABLE:
                raise Conflict(f"schedule cannot be reactivated from status '{publication.status}'")
            publication.status = PublicationStatus.scheduled
            _scheduler().create_schedule(
                publication_id=publication.id, platform=publication.platform, scheduled_at=publication.scheduled_at
            )
            return publication_to_dict(self.repo.refresh(publication))


@dataclass
class DecideScheduleInput:
    schedule_id: str
    account_id: str
    decision: str
    """'approved' | 'rejected'"""


@injectable
class DecideScheduleUseCase:
    """Aprovação/rejeição interna por um aprovador elegível (regras em `approval_eligibility`)."""

    def __init__(self, schedule_repository: ScheduleRepository, uow: UnitOfWork) -> None:
        self.repo = schedule_repository
        self.uow = uow

    def execute(self, input: DecideScheduleInput) -> dict:
        user_id = require_user_id(input.account_id)
        approve = input.decision == "approved"
        verb = "approved" if approve else "rejected"
        with self.uow as session:
            publication, content, workspace = assert_schedule_access(session, uuid.UUID(input.schedule_id), user_id)
            if publication.status != PublicationStatus.pending_approval:
                raise Conflict(f"schedule cannot be {verb} from status '{publication.status}'")
            allowed, error_msg = can_approve(session, publication, workspace, user_id, content.created_by)
            if not allowed:
                raise Conflict(error_msg or "not allowed")

            scheduler = _scheduler()
            if approve:
                publication.status = PublicationStatus.scheduled
                if content.status != ContentStatus.ready:
                    content.status = ContentStatus.approved
                scheduler.create_schedule(
                    publication_id=publication.id, platform=publication.platform, scheduled_at=publication.scheduled_at
                )
            else:
                publication.status = PublicationStatus.canceled
                scheduler.delete_schedule(publication.id)
            scheduler.delete_reminders(publication.id)

            self.repo.add_event(
                ApprovalEvent(
                    publication_id=publication.id, actor_type="internal_user", actor_user_id=user_id, event_type=verb
                )
            )
            result = publication_to_dict(self.repo.refresh(publication))

            creator = self.repo.find_user(content.created_by)
            creator_email = creator.email if creator else None
            creator_name = creator.name if creator else None
            creator_id = creator.id if creator else None
            content_title = content.title
            schedule_url = f"{FRONTEND_URL}/workspaces/{content.workspace_id}/schedules/{publication.id}"

        if creator_email and creator_id != user_id:
            from src.infra.gateways.email.sender import (
                send_approval_decided,  # noqa: PLC0415
            )

            send_approval_decided(creator_email, creator_name, content_title, verb, schedule_url)
        return result
