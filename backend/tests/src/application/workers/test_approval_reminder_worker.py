import uuid
from unittest.mock import MagicMock, patch

from src.application.workers.approval_reminder_worker import (
    ApprovalReminderWorkerHandler,
)
from src.infra.database.models.legacy.content import PublicationStatus

SEND = "src.application.workers.approval_reminder_worker.send_approval_reminder"


def _make_event(publication_id=None, kind="24h"):
    return {"publication_id": str(publication_id or uuid.uuid4()), "kind": kind}


def _make_publication(status=PublicationStatus.pending_approval):
    pub = MagicMock()
    pub.id = uuid.uuid4()
    pub.status = status
    content = MagicMock()
    content.title = "Post X"
    content.workspace_id = uuid.uuid4()
    workspace = MagicMock()
    workspace.name = "Acme"
    content.workspace = workspace
    pub.content = content
    return pub


def _make_approver(user_id=None):
    a = MagicMock()
    a.user_id = user_id or uuid.uuid4()
    return a


def _make_user(email="owner@example.com", name="Owner"):
    u = MagicMock()
    u.email = email
    u.name = name
    return u


def _make_uow(publication, approvers, user):
    session = MagicMock()
    session.query.return_value.filter.return_value.first.side_effect = [publication, user]
    session.query.return_value.filter.return_value.all.return_value = approvers
    uow = MagicMock()
    uow.__enter__ = MagicMock(return_value=session)
    uow.__exit__ = MagicMock(return_value=False)
    return uow, session


class TestApprovalReminderWorkerHandler:
    def test_sends_email_to_pending_approver(self):
        pub = _make_publication()
        approver = _make_approver()
        user = _make_user()
        uow, _ = _make_uow(pub, [approver], user)

        with patch(SEND) as mock_send:
            ApprovalReminderWorkerHandler(uow).handle(_make_event(pub.id, "24h"))

        mock_send.assert_called_once_with(
            to_email="owner@example.com",
            approver_name="Owner",
            content_title="Post X",
            schedule_url=mock_send.call_args.kwargs["schedule_url"],
            kind="24h",
        )

    def test_skips_if_already_decided(self):
        pub = _make_publication(status=PublicationStatus.scheduled)
        session = MagicMock()
        session.query.return_value.filter.return_value.first.return_value = pub
        uow = MagicMock()
        uow.__enter__ = MagicMock(return_value=session)
        uow.__exit__ = MagicMock(return_value=False)

        with patch(SEND) as mock_send:
            ApprovalReminderWorkerHandler(uow).handle(_make_event(pub.id))

        mock_send.assert_not_called()

    def test_skips_internal_email(self):
        pub = _make_publication()
        approver = _make_approver()
        user = _make_user(email="system@auropost.internal")
        uow, _ = _make_uow(pub, [approver], user)

        with patch(SEND) as mock_send:
            ApprovalReminderWorkerHandler(uow).handle(_make_event(pub.id))

        mock_send.assert_not_called()

    def test_does_not_raise_if_email_fails(self):
        pub = _make_publication()
        approver = _make_approver()
        user = _make_user()
        uow, _ = _make_uow(pub, [approver], user)

        with patch(SEND, side_effect=RuntimeError("smtp down")):
            ApprovalReminderWorkerHandler(uow).handle(_make_event(pub.id))  # must not raise

    def test_skips_if_publication_not_found(self):
        session = MagicMock()
        session.query.return_value.filter.return_value.first.return_value = None
        uow = MagicMock()
        uow.__enter__ = MagicMock(return_value=session)
        uow.__exit__ = MagicMock(return_value=False)

        with patch(SEND) as mock_send:
            ApprovalReminderWorkerHandler(uow).handle(_make_event())

        mock_send.assert_not_called()

    def test_records_approval_event(self):
        pub = _make_publication()
        approver = _make_approver()
        user = _make_user()
        uow, session = _make_uow(pub, [approver], user)

        with patch(SEND):
            ApprovalReminderWorkerHandler(uow).handle(_make_event(pub.id, "48h"))

        session.add.assert_called()
        added = session.add.call_args[0][0]
        assert added.event_type == "reminder_48h"

    def test_does_not_raise_on_unexpected_db_error(self):
        uow = MagicMock()
        uow.__enter__ = MagicMock(side_effect=RuntimeError("db down"))
        uow.__exit__ = MagicMock(return_value=False)

        ApprovalReminderWorkerHandler(uow).handle(_make_event())  # must not raise
