"""ChangeSubscriptionUseCase — POST /billing/subscription/change."""

from __future__ import annotations

import logging
import uuid
from dataclasses import dataclass

from src.application.errors.application.resource_not_found import ResourceNotFound
from src.infra.database.repositories.billing_plan_repository import (
    BillingPlanRepository,
)
from src.infra.database.repositories.organization_membership_repository import (
    OrganizationMembershipRepository,
)
from src.infra.database.repositories.subscription_repository import (
    SubscriptionRepository,
)
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable

logger = logging.getLogger(__name__)


@dataclass
class ChangeSubscriptionResult:
    subscription_id: str
    new_plan: str


@injectable
class ChangeSubscriptionUseCase:
    def __init__(
        self,
        organization_membership_repository: OrganizationMembershipRepository,
        subscription_repository: SubscriptionRepository,
        billing_plan_repository: BillingPlanRepository,
        uow: UnitOfWork,
    ) -> None:
        self.organization_membership_repository = organization_membership_repository
        self.subscription_repository = subscription_repository
        self.billing_plan_repository = billing_plan_repository
        self.uow = uow

    def execute(self, user_id: uuid.UUID, plan_lookup_key: str) -> ChangeSubscriptionResult:
        from src.infra.gateways.payments.factory import get_payment_provider

        membership = self.organization_membership_repository.first_membership_for_user(user_id)
        if not membership:
            raise ResourceNotFound("organization not found")

        sub = self.subscription_repository.find_active_for_org(membership.organization_id)
        if not sub:
            raise ResourceNotFound("no active subscription found")

        new_plan = self.billing_plan_repository.find_by_lookup_key(plan_lookup_key)
        if not new_plan:
            raise ResourceNotFound(f"Plan not found for lookup_key '{plan_lookup_key}'")

        provider = get_payment_provider()
        provider.change_subscription(
            external_subscription_id=sub.external_subscription_id,
            new_lookup_key=plan_lookup_key,
        )

        logger.info(
            "change_subscription: sub=%s old_plan_id=%s new_plan_id=%s lookup_key=%s",
            sub.id,
            sub.plan_id,
            new_plan.id,
            plan_lookup_key,
        )
        with self.uow:
            sub.plan_id = new_plan.id

        return ChangeSubscriptionResult(subscription_id=str(sub.id), new_plan=new_plan.name)
