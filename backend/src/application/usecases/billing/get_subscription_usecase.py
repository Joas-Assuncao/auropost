"""GetSubscriptionUseCase — GET /billing/subscription."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import datetime

from src.infra.database.repositories.billing_plan_repository import (
    BillingPlanRepository,
)
from src.infra.database.repositories.organization_membership_repository import (
    OrganizationMembershipRepository,
)
from src.infra.database.repositories.subscription_repository import (
    SubscriptionRepository,
)
from src.kernel.di.injectable import injectable


@dataclass
class QuotaResult:
    used: int
    quota: int
    remaining: int
    period_start: str
    period_end: str
    is_trial: bool
    is_blocked: bool


@dataclass
class SubscriptionResult:
    id: str
    plan_id: str
    plan_name: str
    lookup_key: str | None
    status: str
    current_period_end: datetime
    trial_end: datetime | None
    cancel_at_period_end: bool
    cancel_at: datetime | None


@dataclass
class GetSubscriptionResult:
    subscription: SubscriptionResult | None
    quota: QuotaResult | None


@injectable
class GetSubscriptionUseCase:
    def __init__(
        self,
        organization_membership_repository: OrganizationMembershipRepository,
        subscription_repository: SubscriptionRepository,
        billing_plan_repository: BillingPlanRepository,
    ) -> None:
        self.organization_membership_repository = organization_membership_repository
        self.subscription_repository = subscription_repository
        self.billing_plan_repository = billing_plan_repository

    def execute(self, user_id: uuid.UUID) -> GetSubscriptionResult:
        from src.application.services.quota import check_quota

        membership = self.organization_membership_repository.first_membership_for_user(user_id)
        if not membership:
            return GetSubscriptionResult(subscription=None, quota=None)

        quota_check = check_quota(
            self.organization_membership_repository.session,
            membership.organization_id,
        )
        quota = QuotaResult(
            used=quota_check.used,
            quota=quota_check.quota,
            remaining=quota_check.remaining,
            period_start=quota_check.period_start.isoformat(),
            period_end=quota_check.period_end.isoformat(),
            is_trial=quota_check.is_trial,
            is_blocked=quota_check.is_blocked,
        )

        sub = self.subscription_repository.find_active_for_org(membership.organization_id)
        if not sub:
            return GetSubscriptionResult(subscription=None, quota=quota)

        plan = self.billing_plan_repository.find_by_id(sub.plan_id)
        lookup_key = plan.lookup_key_monthly if plan else None

        return GetSubscriptionResult(
            subscription=SubscriptionResult(
                id=str(sub.id),
                plan_id=str(sub.plan_id),
                plan_name=plan.name if plan else "",
                lookup_key=lookup_key,
                status=sub.status,
                current_period_end=sub.current_period_end,
                trial_end=sub.trial_end,
                cancel_at_period_end=sub.cancel_at_period_end,
                cancel_at=sub.cancel_at,
            ),
            quota=quota,
        )
