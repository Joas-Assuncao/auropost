"""Quota and trial management.

Rules:
- Active subscription  → quota = posts_per_month from Stripe plan metadata;
                         period = current_period_start … current_period_end.
- Trial (no active sub) → quota = TRIAL_POST_QUOTA (6);
                          period = user's trial_end - TRIAL_DAYS … trial_end.
- Expired / no plan    → quota = 0 (all generation blocked).

Quota is tracked per organization (crosses all workspaces) via the `usages`
table with metric="posts_per_month" and period = period_start date.
"""
from __future__ import annotations

import logging
import os
import uuid
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta

from sqlalchemy import text
from sqlalchemy.orm import Session

from src.infra.database.models.legacy.billing import (
    Subscription,
    SubscriptionStatus,
    Usage,
)
from src.infra.gateways.payments.factory import get_payment_provider

logger = logging.getLogger(__name__)

TRIAL_POST_QUOTA: int = int(os.environ.get("TRIAL_POST_QUOTA", "6"))
TRIAL_DAYS: int = 14
TRIAL_DEFAULT_PLAN_LOOKUP_KEY: str = os.environ.get("TRIAL_DEFAULT_PLAN_LOOKUP_KEY", "starter_monthly")
_METRIC = "posts_per_month"


@dataclass
class QuotaPeriod:
    start: date
    end: date
    quota: int
    is_trial: bool


@dataclass
class QuotaCheck:
    remaining: int
    used: int
    quota: int
    period_start: date
    period_end: date
    is_trial: bool
    is_blocked: bool


def _active_subscription(session: Session, org_id: uuid.UUID) -> Subscription | None:
    active_statuses = {SubscriptionStatus.active, SubscriptionStatus.trialing}
    return (
        session.query(Subscription)
        .filter(
            Subscription.organization_id == org_id,
            Subscription.status.in_(active_statuses),
        )
        .order_by(Subscription.created_at.desc())
        .first()
    )


def resolve_period(session: Session, org_id: uuid.UUID) -> QuotaPeriod | None:
    """Return the billing period and quota for the org, or None if blocked."""
    sub = _active_subscription(session, org_id)

    if sub:
        # Check for trial period within the subscription
        now = datetime.now(UTC)
        if sub.trial_end and sub.trial_end > now and sub.status == SubscriptionStatus.trialing:
            trial_start = sub.trial_end - timedelta(days=TRIAL_DAYS)
            return QuotaPeriod(
                start=trial_start.date(),
                end=sub.trial_end.date(),
                quota=TRIAL_POST_QUOTA,
                is_trial=True,
            )

        # Active paid subscription — get quota from Stripe metadata
        plan = sub.plan
        lookup_key = plan.lookup_key_monthly or plan.lookup_key_yearly
        try:
            provider = get_payment_provider()
            limits = provider.get_plan_limits(lookup_key)
            quota = limits.get(_METRIC, 0)
        except Exception:
            logger.exception("Failed to fetch plan limits for lookup_key=%s", lookup_key)
            quota = 0

        return QuotaPeriod(
            start=sub.current_period_start.date(),
            end=sub.current_period_end.date(),
            quota=quota,
            is_trial=False,
        )

    return None  # no active subscription → blocked


def get_usage(session: Session, org_id: uuid.UUID, period_start: date) -> int:
    usage = (
        session.query(Usage)
        .filter(
            Usage.organization_id == org_id,
            Usage.metric == _METRIC,
            Usage.period == period_start,
        )
        .first()
    )
    return usage.value if usage else 0


def get_remaining(session: Session, org_id: uuid.UUID) -> int:
    period = resolve_period(session, org_id)
    if not period:
        return 0
    used = get_usage(session, org_id, period.start)
    return max(0, period.quota - used)


def increment_usage(session: Session, org_id: uuid.UUID, by: int = 1) -> None:
    """Atomically increment usage using an upsert (thread/concurrent-safe)."""
    period = resolve_period(session, org_id)
    if not period:
        return

    session.execute(
        text("""
            INSERT INTO usages (id, organization_id, metric, value, period)
            VALUES (gen_random_uuid(), :org_id, :metric, :by, :period)
            ON CONFLICT (organization_id, metric, period)
            DO UPDATE SET value = usages.value + :by
        """),
        {"org_id": str(org_id), "metric": _METRIC, "by": by, "period": str(period.start)},
    )


def check_quota(session: Session, org_id: uuid.UUID, units: int = 1) -> QuotaCheck:
    """Return quota status. `units` is how many posts this action would consume
    (e.g. slide_count for a carousel). Call assert_can_generate for a raising
    version."""
    period = resolve_period(session, org_id)
    if not period:
        today = datetime.now(UTC).date()
        return QuotaCheck(
            remaining=0, used=0, quota=0,
            period_start=today, period_end=today, is_trial=False, is_blocked=True,
        )

    used = get_usage(session, org_id, period.start)
    remaining = max(0, period.quota - used)
    return QuotaCheck(
        remaining=remaining,
        used=used,
        quota=period.quota,
        period_start=period.start,
        period_end=period.end,
        is_trial=period.is_trial,
        is_blocked=remaining < units,
    )


def assert_can_generate(session: Session, org_id: uuid.UUID, units: int = 1) -> QuotaCheck:
    """Check quota and raise 402 (`QUOTA_EXCEEDED`) if blocked. `units` is how
    many posts this action would consume (e.g. slide_count for a carousel)."""
    from src.application.errors.application.coded_error import (
        CodedError,  # noqa: PLC0415
    )
    from src.application.errors.error_code import ErrorCode  # noqa: PLC0415

    result = check_quota(session, org_id, units=units)
    if result.is_blocked:
        raise CodedError(
            402,
            ErrorCode.QUOTA_EXCEEDED,
            "quota exceeded",
            remaining=result.remaining,
            quota=result.quota,
            is_trial=result.is_trial,
            period_start=str(result.period_start),
        )
    return result
