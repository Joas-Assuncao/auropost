from datetime import UTC, datetime, timedelta
from unittest.mock import MagicMock

from src.application.workers.editorial_plan_expiry_worker import (
    EditorialPlanExpiryWorkerHandler,
)


def _today():
    return datetime.now(UTC).date()


def _make_item(approval_status="pending"):
    item = MagicMock()
    item.approval_status = approval_status
    return item


def _make_plan(status="ready", period_end=None, items=None):
    plan = MagicMock()
    plan.status = status
    plan.period_end = period_end if period_end is not None else _today() - timedelta(days=1)
    plan.items = items or []
    return plan


def _make_uow(plans):
    session = MagicMock()
    session.query.return_value.filter.return_value.all.return_value = plans
    uow = MagicMock()
    uow.__enter__ = MagicMock(return_value=session)
    uow.__exit__ = MagicMock(return_value=False)
    return uow, session


class TestEditorialPlanExpiryWorkerHandler:
    def test_expires_plan_and_rejects_pending_items(self):
        pending_item = _make_item("pending")
        plan = _make_plan(status="ready", items=[pending_item])
        uow, _ = _make_uow([plan])

        EditorialPlanExpiryWorkerHandler(uow).handle({})

        assert plan.status == "expired"
        assert pending_item.approval_status == "rejected"

    def test_does_not_touch_approved_items(self):
        approved_item = _make_item("approved")
        plan = _make_plan(status="ready", items=[approved_item])
        uow, _ = _make_uow([plan])

        EditorialPlanExpiryWorkerHandler(uow).handle({})

        assert plan.status == "expired"
        assert approved_item.approval_status == "approved"

    def test_ignores_plans_not_yet_expired(self):
        uow, session = _make_uow([])

        EditorialPlanExpiryWorkerHandler(uow).handle({})

        session.query.return_value.filter.assert_called_once()

    def test_swallows_unexpected_exceptions(self):
        uow = MagicMock()
        uow.__enter__ = MagicMock(side_effect=RuntimeError("db down"))
        uow.__exit__ = MagicMock(return_value=False)

        EditorialPlanExpiryWorkerHandler(uow).handle({})  # must not raise
