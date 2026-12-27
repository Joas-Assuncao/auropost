from __future__ import annotations

import uuid
from datetime import UTC, date, datetime
from unittest.mock import MagicMock

from src.application.usecases.billing.get_subscription_usecase import (
    GetSubscriptionUseCase,
)


def _make_quota_check():
    quota = MagicMock()
    quota.used = 2
    quota.quota = 10
    quota.remaining = 8
    quota.period_start = date(2026, 1, 1)
    quota.period_end = date(2026, 1, 31)
    quota.is_trial = False
    quota.is_blocked = False
    return quota


class TestGetSubscriptionUseCase:
    def test_returns_none_subscription_and_none_quota_when_no_membership(self):
        org_repo = MagicMock()
        org_repo.first_membership_for_user.return_value = None
        usecase = GetSubscriptionUseCase(org_repo, MagicMock(), MagicMock())

        result = usecase.execute(uuid.uuid4())

        assert result.subscription is None
        assert result.quota is None

    def test_returns_quota_without_subscription_when_no_active_sub(self, monkeypatch):
        org_repo = MagicMock()
        org_repo.first_membership_for_user.return_value = MagicMock(organization_id=uuid.uuid4())
        sub_repo = MagicMock()
        sub_repo.find_active_for_org.return_value = None

        monkeypatch.setattr(
            "src.application.services.quota.check_quota", lambda session, org_id: _make_quota_check()
        )

        usecase = GetSubscriptionUseCase(org_repo, sub_repo, MagicMock())
        result = usecase.execute(uuid.uuid4())

        assert result.subscription is None
        assert result.quota is not None
        assert result.quota.remaining == 8

    def test_returns_subscription_with_plan_details(self, monkeypatch):
        org_repo = MagicMock()
        org_repo.first_membership_for_user.return_value = MagicMock(organization_id=uuid.uuid4())

        plan_id = uuid.uuid4()
        sub = MagicMock()
        sub.id = uuid.uuid4()
        sub.plan_id = plan_id
        sub.status = "active"
        sub.current_period_end = datetime(2026, 2, 1, tzinfo=UTC)
        sub.trial_end = None
        sub.cancel_at_period_end = False
        sub.cancel_at = None
        sub_repo = MagicMock()
        sub_repo.find_active_for_org.return_value = sub

        plan = MagicMock(name="Growth", lookup_key_monthly="growth_monthly")
        plan.name = "Growth"
        plan_repo = MagicMock()
        plan_repo.find_by_id.return_value = plan

        monkeypatch.setattr(
            "src.application.services.quota.check_quota", lambda session, org_id: _make_quota_check()
        )

        usecase = GetSubscriptionUseCase(org_repo, sub_repo, plan_repo)
        result = usecase.execute(uuid.uuid4())

        assert result.subscription.plan_name == "Growth"
        assert result.subscription.lookup_key == "growth_monthly"
        assert result.subscription.status == "active"
        assert result.subscription.cancel_at_period_end is False
        assert result.subscription.cancel_at is None

    def test_returns_subscription_with_scheduled_cancellation(self, monkeypatch):
        org_repo = MagicMock()
        org_repo.first_membership_for_user.return_value = MagicMock(organization_id=uuid.uuid4())

        plan_id = uuid.uuid4()
        cancel_at = datetime(2026, 2, 1, tzinfo=UTC)
        sub = MagicMock()
        sub.id = uuid.uuid4()
        sub.plan_id = plan_id
        sub.status = "active"
        sub.current_period_end = cancel_at
        sub.trial_end = None
        sub.cancel_at_period_end = True
        sub.cancel_at = cancel_at
        sub_repo = MagicMock()
        sub_repo.find_active_for_org.return_value = sub

        plan = MagicMock(name="Growth", lookup_key_monthly="growth_monthly")
        plan.name = "Growth"
        plan_repo = MagicMock()
        plan_repo.find_by_id.return_value = plan

        monkeypatch.setattr(
            "src.application.services.quota.check_quota", lambda session, org_id: _make_quota_check()
        )

        usecase = GetSubscriptionUseCase(org_repo, sub_repo, plan_repo)
        result = usecase.execute(uuid.uuid4())

        assert result.subscription.cancel_at_period_end is True
        assert result.subscription.cancel_at == cancel_at
