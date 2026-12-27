import uuid
from datetime import UTC, datetime, timedelta
from unittest.mock import MagicMock, patch

import pytest

from src.application.errors.application.coded_error import CodedError
from src.application.errors.error_code import ErrorCode


class TestResolvedPeriod:
    def test_returns_none_when_no_subscription(self):
        from src.application.services.quota import resolve_period

        session = MagicMock()
        session.query.return_value.filter.return_value.order_by.return_value.first.return_value = None

        result = resolve_period(session, uuid.uuid4())

        assert result is None

    def test_returns_trial_period_for_trialing_subscription(self):
        from src.application.services.quota import (
            TRIAL_DAYS,
            TRIAL_POST_QUOTA,
            resolve_period,
        )
        from src.infra.database.models.legacy.billing import SubscriptionStatus

        trial_end = datetime.now(UTC) + timedelta(days=7)
        mock_sub = MagicMock()
        mock_sub.status = SubscriptionStatus.trialing
        mock_sub.trial_end = trial_end

        session = MagicMock()
        session.query.return_value.filter.return_value.order_by.return_value.first.return_value = mock_sub

        result = resolve_period(session, uuid.uuid4())

        assert result is not None
        assert result.is_trial is True
        assert result.quota == TRIAL_POST_QUOTA
        expected_start = (trial_end - timedelta(days=TRIAL_DAYS)).date()
        assert result.start == expected_start

    def test_returns_plan_quota_for_active_subscription(self):
        from src.application.services.quota import resolve_period
        from src.infra.database.models.legacy.billing import SubscriptionStatus

        now = datetime.now(UTC)
        mock_plan = MagicMock()
        mock_plan.lookup_key_monthly = "growth-monthly"
        mock_plan.lookup_key_yearly = None

        mock_sub = MagicMock()
        mock_sub.status = SubscriptionStatus.active
        mock_sub.trial_end = None
        mock_sub.plan = mock_plan
        mock_sub.current_period_start = now - timedelta(days=10)
        mock_sub.current_period_end = now + timedelta(days=20)

        session = MagicMock()
        session.query.return_value.filter.return_value.order_by.return_value.first.return_value = mock_sub

        with patch("src.application.services.quota.get_payment_provider") as mock_provider_fn:
            mock_provider = MagicMock()
            mock_provider.get_plan_limits.return_value = {"posts_per_month": 12}
            mock_provider_fn.return_value = mock_provider

            result = resolve_period(session, uuid.uuid4())

        assert result is not None
        assert result.is_trial is False
        assert result.quota == 12


class TestGetUsage:
    def test_returns_zero_when_no_usage_record(self):
        from src.application.services.quota import get_usage

        session = MagicMock()
        session.query.return_value.filter.return_value.first.return_value = None

        result = get_usage(session, uuid.uuid4(), datetime.now(UTC).date())

        assert result == 0

    def test_returns_value_from_existing_record(self):
        from src.application.services.quota import get_usage

        mock_usage = MagicMock()
        mock_usage.value = 5

        session = MagicMock()
        session.query.return_value.filter.return_value.first.return_value = mock_usage

        result = get_usage(session, uuid.uuid4(), datetime.now(UTC).date())

        assert result == 5


class TestAssertCanGenerate:
    def test_raises_402_when_no_active_subscription(self):
        from src.application.services.quota import assert_can_generate

        session = MagicMock()
        session.query.return_value.filter.return_value.order_by.return_value.first.return_value = None

        with pytest.raises(CodedError) as exc:
            assert_can_generate(session, uuid.uuid4())

        assert exc.value.status_code == 402

    def test_raises_402_when_quota_exhausted(self):
        from src.application.services.quota import assert_can_generate
        from src.infra.database.models.legacy.billing import SubscriptionStatus

        now = datetime.now(UTC)
        mock_plan = MagicMock()
        mock_plan.lookup_key_monthly = "starter-monthly"
        mock_plan.lookup_key_yearly = None

        mock_sub = MagicMock()
        mock_sub.status = SubscriptionStatus.active
        mock_sub.trial_end = None
        mock_sub.plan = mock_plan
        mock_sub.current_period_start = now - timedelta(days=5)
        mock_sub.current_period_end = now + timedelta(days=25)

        mock_usage = MagicMock()
        mock_usage.value = 8  # already at limit

        session = MagicMock()
        # Return subscription
        session.query.return_value.filter.return_value.order_by.return_value.first.return_value = mock_sub

        with patch("src.application.services.quota.get_payment_provider") as mock_provider_fn, \
             patch("src.application.services.quota.get_usage", return_value=8):
            mock_provider = MagicMock()
            mock_provider.get_plan_limits.return_value = {"posts_per_month": 8}
            mock_provider_fn.return_value = mock_provider

            with pytest.raises(CodedError) as exc:
                assert_can_generate(session, uuid.uuid4())

        assert exc.value.status_code == 402
        assert exc.value.code == ErrorCode.QUOTA_EXCEEDED
        assert exc.value.extra["remaining"] == 0

    def test_returns_check_when_quota_available(self):
        from src.application.services.quota import assert_can_generate
        from src.infra.database.models.legacy.billing import SubscriptionStatus

        now = datetime.now(UTC)
        mock_plan = MagicMock()
        mock_plan.lookup_key_monthly = "growth-monthly"
        mock_plan.lookup_key_yearly = None

        mock_sub = MagicMock()
        mock_sub.status = SubscriptionStatus.active
        mock_sub.trial_end = None
        mock_sub.plan = mock_plan
        mock_sub.current_period_start = now - timedelta(days=5)
        mock_sub.current_period_end = now + timedelta(days=25)

        session = MagicMock()
        session.query.return_value.filter.return_value.order_by.return_value.first.return_value = mock_sub

        with patch("src.application.services.quota.get_payment_provider") as mock_provider_fn, \
             patch("src.application.services.quota.get_usage", return_value=3):
            mock_provider = MagicMock()
            mock_provider.get_plan_limits.return_value = {"posts_per_month": 12}
            mock_provider_fn.return_value = mock_provider

            result = assert_can_generate(session, uuid.uuid4())

        assert result.remaining == 9
        assert result.is_blocked is False

    def test_raises_402_when_units_exceed_remaining(self):
        from src.application.services.quota import assert_can_generate
        from src.infra.database.models.legacy.billing import SubscriptionStatus

        now = datetime.now(UTC)
        mock_plan = MagicMock()
        mock_plan.lookup_key_monthly = "starter-monthly"
        mock_plan.lookup_key_yearly = None

        mock_sub = MagicMock()
        mock_sub.status = SubscriptionStatus.active
        mock_sub.trial_end = None
        mock_sub.plan = mock_plan
        mock_sub.current_period_start = now - timedelta(days=5)
        mock_sub.current_period_end = now + timedelta(days=25)

        session = MagicMock()
        session.query.return_value.filter.return_value.order_by.return_value.first.return_value = mock_sub

        with patch("src.application.services.quota.get_payment_provider") as mock_provider_fn, \
             patch("src.application.services.quota.get_usage", return_value=6):
            mock_provider = MagicMock()
            mock_provider.get_plan_limits.return_value = {"posts_per_month": 8}
            mock_provider_fn.return_value = mock_provider

            # remaining=2, but a 3-slide carousel needs 3 units
            with pytest.raises(CodedError) as exc:
                assert_can_generate(session, uuid.uuid4(), units=3)

        assert exc.value.status_code == 402
        assert exc.value.extra["remaining"] == 2

    def test_allows_when_units_fit_remaining(self):
        from src.application.services.quota import assert_can_generate
        from src.infra.database.models.legacy.billing import SubscriptionStatus

        now = datetime.now(UTC)
        mock_plan = MagicMock()
        mock_plan.lookup_key_monthly = "starter-monthly"
        mock_plan.lookup_key_yearly = None

        mock_sub = MagicMock()
        mock_sub.status = SubscriptionStatus.active
        mock_sub.trial_end = None
        mock_sub.plan = mock_plan
        mock_sub.current_period_start = now - timedelta(days=5)
        mock_sub.current_period_end = now + timedelta(days=25)

        session = MagicMock()
        session.query.return_value.filter.return_value.order_by.return_value.first.return_value = mock_sub

        with patch("src.application.services.quota.get_payment_provider") as mock_provider_fn, \
             patch("src.application.services.quota.get_usage", return_value=5):
            mock_provider = MagicMock()
            mock_provider.get_plan_limits.return_value = {"posts_per_month": 8}
            mock_provider_fn.return_value = mock_provider

            result = assert_can_generate(session, uuid.uuid4(), units=3)

        assert result.remaining == 3
        assert result.is_blocked is False
