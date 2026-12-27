from __future__ import annotations

import uuid
from unittest.mock import MagicMock, patch

import pytest

from src.application.errors.application.forbidden import Forbidden
from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.errors.application.unprocessable import Unprocessable
from src.application.usecases.approval.assign_approvers_usecase import (
    AssignApproversInput,
    AssignApproversUseCase,
)
from src.infra.database.models.legacy.user import OrganizationRole

_MOD = "src.application.usecases.approval.assign_approvers_usecase"


def _make_uow():
    uow = MagicMock()
    uow.__enter__ = MagicMock(return_value=MagicMock())
    uow.__exit__ = MagicMock(return_value=False)
    return uow


def _schedule():
    publication = MagicMock()
    publication.id = uuid.uuid4()
    content = MagicMock()
    content.title = "Post"
    content.workspace_id = uuid.uuid4()
    workspace = MagicMock()
    workspace.organization_id = uuid.uuid4()
    return publication, content, workspace


def _run(repo, role=OrganizationRole.manager, user_ids=None, scheduler=None, send=None):
    schedule = _schedule()
    scheduler = scheduler or MagicMock()
    send = send or MagicMock()
    with patch(f"{_MOD}.assert_schedule_access", return_value=schedule), \
            patch(f"{_MOD}.get_user_role_in_workspace", return_value=role), \
            patch("src.infra.gateways.scheduler.factory.get_scheduler", return_value=scheduler), \
            patch("src.infra.gateways.email.sender.send_approval_requested", send):
        result = AssignApproversUseCase(repo, _make_uow()).execute(
            AssignApproversInput(
                schedule_id=str(uuid.uuid4()),
                account_id=str(uuid.uuid4()),
                user_ids=user_ids if user_ids is not None else [str(uuid.uuid4())],
            )
        )
    return result, schedule


class TestAssignApproversUseCase:
    def test_assigns_new_approver_sends_email_and_creates_reminders(self):
        approver_user = MagicMock(email="ana@x.com")
        approver_user.name = "Ana"
        repo = MagicMock()
        repo.find_member_with_roles.return_value = MagicMock()
        repo.find_approver.return_value = None
        repo.find_user.return_value = approver_user
        ca = MagicMock(position=0, assigned_at=None)
        ca.id = uuid.uuid4()
        ca.user_id = uuid.uuid4()
        ca.assigned_by = uuid.uuid4()
        repo.list_approvers.return_value = [(ca, approver_user)]
        scheduler = MagicMock()
        send = MagicMock()

        result, (publication, _c, _w) = _run(repo, scheduler=scheduler, send=send)

        repo.add_approver.assert_called_once()
        repo.add_event.assert_called_once()
        assert repo.add_event.call_args.args[0].event_type == "requested"
        send.assert_called_once()
        assert send.call_args.args[:3] == ("ana@x.com", "Ana", "Post")
        assert [c.args[1] for c in scheduler.create_reminder.call_args_list] == ["24h", "48h"]
        assert result == [
            {
                "id": str(ca.id),
                "user_id": str(ca.user_id),
                "user_name": "Ana",
                "user_email": "ana@x.com",
                "position": 0,
                "assigned_at": None,
                "assigned_by": str(ca.assigned_by),
            }
        ]

    def test_skips_already_assigned_without_email_or_reminder(self):
        repo = MagicMock()
        repo.find_member_with_roles.return_value = MagicMock()
        repo.find_approver.return_value = MagicMock()
        repo.list_approvers.return_value = []
        scheduler = MagicMock()
        send = MagicMock()

        _run(repo, scheduler=scheduler, send=send)

        repo.add_approver.assert_not_called()
        send.assert_not_called()
        scheduler.create_reminder.assert_not_called()

    def test_raises_forbidden_for_non_manager(self):
        with pytest.raises(Forbidden):
            _run(MagicMock(), role=OrganizationRole.reviewer)

    def test_raises_unprocessable_for_ineligible_user(self):
        repo = MagicMock()
        repo.find_member_with_roles.return_value = None

        with pytest.raises(Unprocessable):
            _run(repo)

    def test_raises_not_found_when_user_row_missing(self):
        repo = MagicMock()
        repo.find_member_with_roles.return_value = MagicMock()
        repo.find_approver.return_value = None
        repo.find_user.return_value = None

        with pytest.raises(ResourceNotFound):
            _run(repo)
