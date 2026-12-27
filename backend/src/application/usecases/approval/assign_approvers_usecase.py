"""AssignApproversUseCase — POST /schedules/{schedule_id}/approvers."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from src.application.errors.application.forbidden import Forbidden
from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.errors.application.unprocessable import Unprocessable
from src.application.services.approval_eligibility import (
    APPROVER_ROLES,
    get_user_role_in_workspace,
)
from src.application.services.authorization import (
    assert_schedule_access,
    require_user_id,
)
from src.infra.database.models.legacy.content import ApprovalEvent
from src.infra.database.models.legacy.user import OrganizationRole
from src.infra.database.repositories.approval_repository import ApprovalRepository
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable
from src.shared.config.env import FRONTEND_URL


@dataclass
class AssignApproversInput:
    schedule_id: str
    account_id: str
    user_ids: list[str]


@injectable
class AssignApproversUseCase:
    def __init__(self, approval_repository: ApprovalRepository, uow: UnitOfWork) -> None:
        self.repo = approval_repository
        self.uow = uow

    def execute(self, input: AssignApproversInput) -> list[dict]:
        requester_id = require_user_id(input.account_id)
        schedule_id = uuid.UUID(input.schedule_id)
        eligible_roles = [r.value for r in APPROVER_ROLES]
        emails_to_notify: list[tuple[str, str]] = []

        with self.uow as session:
            publication, content, workspace = assert_schedule_access(session, schedule_id, requester_id)

            requester_role = get_user_role_in_workspace(session, workspace, requester_id)
            if requester_role not in {OrganizationRole.owner, OrganizationRole.manager}:
                raise Forbidden("only managers or owners can assign approvers")

            for raw_uid in input.user_ids:
                uid = uuid.UUID(raw_uid)
                if self.repo.find_member_with_roles(workspace.organization_id, uid, eligible_roles) is None:
                    raise Unprocessable(f"user {uid} is not an eligible approver in this organization")
                if self.repo.find_approver(publication.id, uid) is not None:
                    continue
                approver_user = self.repo.find_user(uid)
                if approver_user is None:
                    raise ResourceNotFound(f"user {uid} not found")
                self.repo.add_approver(publication.id, uid, requester_id)
                if approver_user.email:
                    emails_to_notify.append((approver_user.email, approver_user.name))

            self.repo.add_event(
                ApprovalEvent(
                    publication_id=publication.id,
                    actor_type="internal_user",
                    actor_user_id=requester_id,
                    event_type="requested",
                )
            )
            self.repo.flush()

            approvers = [
                {
                    "id": str(ca.id),
                    "user_id": str(ca.user_id),
                    "user_name": u.name if u else "",
                    "user_email": u.email if u else "",
                    "position": ca.position,
                    "assigned_at": ca.assigned_at.isoformat() if ca.assigned_at else None,
                    "assigned_by": str(ca.assigned_by) if ca.assigned_by else None,
                }
                for (ca, u) in self.repo.list_approvers(publication.id)
            ]
            schedule_url = f"{FRONTEND_URL}/workspaces/{content.workspace_id}/schedules/{publication.id}"
            content_title = content.title
            publication_id = publication.id

        if emails_to_notify:
            from src.infra.gateways.email.sender import (
                send_approval_requested,  # noqa: PLC0415
            )
            from src.infra.gateways.scheduler.factory import (
                get_scheduler,  # noqa: PLC0415
            )

            for email, name in emails_to_notify:
                send_approval_requested(email, name, content_title, schedule_url)
            now = datetime.now(UTC)
            scheduler = get_scheduler()
            scheduler.create_reminder(publication_id, "24h", now + timedelta(hours=24))
            scheduler.create_reminder(publication_id, "48h", now + timedelta(hours=48))

        return approvers
