from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from unittest.mock import MagicMock, patch

from src.application.workers.cadence_orchestrator import CadenceOrchestratorHandler

_MODULE = "src.application.workers.cadence_orchestrator"


def _make_session():
    session = MagicMock()
    session.__enter__ = MagicMock(return_value=session)
    session.__exit__ = MagicMock(return_value=False)
    return session


class TestCadenceOrchestratorHandler:
    def test_dispatches_metric_collection_replanning_and_alerts(self):
        session = _make_session()
        dispatcher = MagicMock()

        with patch(f"{_MODULE}.session_scope", return_value=session), \
             patch(f"{_MODULE}.get_worker_dispatcher", return_value=dispatcher), \
             patch(f"{_MODULE}._run_metric_collection", return_value=2) as run_collect, \
             patch(f"{_MODULE}._run_replanning", return_value=1) as run_replan, \
             patch(f"{_MODULE}._run_queue_alerts", return_value=3) as run_alerts:
            CadenceOrchestratorHandler().handle({})

        run_collect.assert_called_once()
        run_replan.assert_called_once()
        run_alerts.assert_called_once()

    def test_uses_three_independent_sessions(self):
        sessions = [_make_session(), _make_session(), _make_session()]

        with patch(f"{_MODULE}.session_scope", side_effect=sessions) as mock_scope, \
             patch(f"{_MODULE}.get_worker_dispatcher", return_value=MagicMock()), \
             patch(f"{_MODULE}._run_metric_collection", return_value=0), \
             patch(f"{_MODULE}._run_replanning", return_value=0), \
             patch(f"{_MODULE}._run_queue_alerts", return_value=0):
            CadenceOrchestratorHandler().handle({})

        assert mock_scope.call_count == 3


class TestRunMetricCollection:
    def test_dispatches_insights_collect_per_account_with_active_publications(self):
        from src.application.workers.cadence_orchestrator import _run_metric_collection

        session = MagicMock()
        account_id = uuid.uuid4()
        account = MagicMock(id=account_id, deleted_at=None)
        session.query.return_value.filter.return_value.first.return_value = account
        dispatcher = MagicMock()

        with patch(
            f"{_MODULE}._collect_due_windows",
            return_value={account_id: [{"publication_id": "p1", "window_key": "d1"}]},
        ):
            n = _run_metric_collection(session, dispatcher, datetime.now(UTC))

        assert n == 1
        dispatcher.dispatch.assert_called_once()
        key, payload = dispatcher.dispatch.call_args.args
        assert key == "insights_collect"
        assert payload["social_account_id"] == str(account_id)

    def test_skips_deleted_account(self):
        from src.application.workers.cadence_orchestrator import _run_metric_collection

        session = MagicMock()
        account_id = uuid.uuid4()
        session.query.return_value.filter.return_value.first.return_value = MagicMock(deleted_at=datetime.now(UTC))
        dispatcher = MagicMock()

        with patch(f"{_MODULE}._collect_due_windows", return_value={account_id: [{"publication_id": "p1", "window_key": "d1"}]}):
            _run_metric_collection(session, dispatcher, datetime.now(UTC))

        dispatcher.dispatch.assert_not_called()


class TestRunReplanning:
    def test_dispatches_editorial_plan_when_no_active_plan(self):
        from src.application.workers.cadence_orchestrator import _run_replanning

        workspace = MagicMock(id=uuid.uuid4())
        session = MagicMock()
        session.query.return_value.join.return_value.filter.return_value.all.return_value = [workspace]
        session.query.return_value.filter.return_value.count.return_value = 1
        session.query.return_value.filter.return_value.order_by.return_value.first.return_value = None
        dispatcher = MagicMock()

        n = _run_replanning(session, dispatcher, datetime.now(UTC))

        assert n == 1
        key, payload = dispatcher.dispatch.call_args.args
        assert key == "editorial_plan"
        assert payload["workspace_id"] == str(workspace.id)

    def test_skips_workspace_without_publishable_account(self):
        from src.application.workers.cadence_orchestrator import _run_replanning

        workspace = MagicMock(id=uuid.uuid4())
        session = MagicMock()
        session.query.return_value.join.return_value.filter.return_value.all.return_value = [workspace]
        session.query.return_value.filter.return_value.count.return_value = 0
        dispatcher = MagicMock()

        n = _run_replanning(session, dispatcher, datetime.now(UTC))

        assert n == 0
        dispatcher.dispatch.assert_not_called()

    def test_skips_workspace_with_enough_runway(self):
        from src.application.workers.cadence_orchestrator import _run_replanning

        workspace = MagicMock(id=uuid.uuid4())
        far_future_plan = MagicMock(period_end=(datetime.now(UTC).date() + timedelta(days=30)))
        session = MagicMock()
        session.query.return_value.join.return_value.filter.return_value.all.return_value = [workspace]
        session.query.return_value.filter.return_value.count.return_value = 1
        session.query.return_value.filter.return_value.order_by.return_value.first.return_value = far_future_plan
        dispatcher = MagicMock()

        n = _run_replanning(session, dispatcher, datetime.now(UTC))

        assert n == 0
        dispatcher.dispatch.assert_not_called()


class TestRunQueueAlerts:
    def test_sends_alert_when_pending_below_minimum(self):
        from src.application.workers.cadence_orchestrator import _run_queue_alerts

        workspace = MagicMock(id=uuid.uuid4(), queue_alert_sent_at=None, organization_id=uuid.uuid4())
        session = MagicMock()
        session.query.return_value.filter.return_value.all.return_value = [workspace]
        session.query.return_value.join.return_value.filter.return_value.count.return_value = 1

        with patch(f"{_MODULE}._send_queue_empty_alert") as mock_send:
            n = _run_queue_alerts(session, datetime.now(UTC))

        assert n == 1
        mock_send.assert_called_once()
        assert workspace.queue_alert_sent_at is not None

    def test_skips_when_recently_alerted(self):
        from src.application.workers.cadence_orchestrator import _run_queue_alerts

        workspace = MagicMock(id=uuid.uuid4(), queue_alert_sent_at=datetime.now(UTC), organization_id=uuid.uuid4())
        session = MagicMock()
        session.query.return_value.filter.return_value.all.return_value = [workspace]
        session.query.return_value.join.return_value.filter.return_value.count.return_value = 0

        with patch(f"{_MODULE}._send_queue_empty_alert") as mock_send:
            n = _run_queue_alerts(session, datetime.now(UTC))

        assert n == 0
        mock_send.assert_not_called()

    def test_skips_when_enough_pending_items(self):
        from src.application.workers.cadence_orchestrator import _run_queue_alerts

        workspace = MagicMock(id=uuid.uuid4(), queue_alert_sent_at=None, organization_id=uuid.uuid4())
        session = MagicMock()
        session.query.return_value.filter.return_value.all.return_value = [workspace]
        session.query.return_value.join.return_value.filter.return_value.count.return_value = 5

        with patch(f"{_MODULE}._send_queue_empty_alert") as mock_send:
            n = _run_queue_alerts(session, datetime.now(UTC))

        assert n == 0
        mock_send.assert_not_called()


class TestSendQueueEmptyAlert:
    def test_sends_to_owners_and_managers_only(self):
        from src.application.workers.cadence_orchestrator import _send_queue_empty_alert

        workspace = MagicMock(id=uuid.uuid4(), organization_id=uuid.uuid4())
        workspace.name = "Acme"
        member = MagicMock(user_id=uuid.uuid4())
        user = MagicMock(email="owner@example.com", name="Owner")

        session = MagicMock()
        session.query.return_value.filter.return_value.all.return_value = [member]
        session.query.return_value.filter.return_value.first.return_value = user

        with patch(f"{_MODULE}.send_queue_empty") as mock_send:
            _send_queue_empty_alert(session, workspace, 2)

        mock_send.assert_called_once_with(
            to_email="owner@example.com",
            workspace_name="Acme",
            workspace_url=mock_send.call_args.kwargs["workspace_url"],
            days_remaining=2,
        )

    def test_does_not_raise_if_email_fails(self):
        from src.application.workers.cadence_orchestrator import _send_queue_empty_alert

        workspace = MagicMock(id=uuid.uuid4(), organization_id=uuid.uuid4())
        workspace.name = "Acme"
        member = MagicMock(user_id=uuid.uuid4())
        user = MagicMock(email="owner@example.com")

        session = MagicMock()
        session.query.return_value.filter.return_value.all.return_value = [member]
        session.query.return_value.filter.return_value.first.return_value = user

        with patch(f"{_MODULE}.send_queue_empty", side_effect=RuntimeError("smtp down")):
            _send_queue_empty_alert(session, workspace, 2)  # must not raise
