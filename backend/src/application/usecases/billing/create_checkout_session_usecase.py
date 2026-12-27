"""CreateCheckoutSessionUseCase — POST /billing/checkout-session."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from src.application.errors.application.conflict import Conflict
from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.errors.http.bad_request import BadRequest
from src.application.services.quota import TRIAL_DAYS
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
class CheckoutSessionInput:
    plan_lookup_key: str
    success_url: str
    cancel_url: str


@dataclass
class CheckoutSessionResult:
    checkout_url: str
    session_id: str


@injectable
class CreateCheckoutSessionUseCase:
    def __init__(
        self,
        organization_membership_repository: OrganizationMembershipRepository,
        subscription_repository: SubscriptionRepository,
        billing_plan_repository: BillingPlanRepository,
    ) -> None:
        self.organization_membership_repository = organization_membership_repository
        self.subscription_repository = subscription_repository
        self.billing_plan_repository = billing_plan_repository

    def execute(self, user_id: uuid.UUID, email: str, data: CheckoutSessionInput) -> CheckoutSessionResult:
        from src.infra.gateways.payments.factory import get_payment_provider

        memberships = self.organization_membership_repository.list_memberships_for_user(user_id)
        if not memberships:
            raise BadRequest("user has no organization")
        if len(memberships) > 1:
            raise Conflict("multiple organizations not supported yet")

        organization_id = memberships[0].organization_id

        if self.subscription_repository.find_non_terminal_for_org(organization_id):
            raise Conflict("organization already has an active subscription")

        plan = self.billing_plan_repository.find_by_lookup_key(data.plan_lookup_key)
        if not plan:
            raise ResourceNotFound(f"Plan not found for lookup_key '{data.plan_lookup_key}'")

        canceled_sub = self.subscription_repository.find_latest_canceled_for_org(organization_id)

        provider = get_payment_provider()

        customer_id = None
        if (
            canceled_sub
            and canceled_sub.external_customer_id
            and provider.customer_exists(canceled_sub.external_customer_id)
        ):
            customer_id = canceled_sub.external_customer_id

        if customer_id is None:
            customer_id = provider.create_customer(
                email=email,
                metadata={"organization_id": str(organization_id)},
            )

        result = provider.create_checkout_session(
            customer_id=customer_id,
            lookup_key=data.plan_lookup_key,
            trial_days=TRIAL_DAYS,
            metadata={
                "organization_id": str(organization_id),
                "plan_id": str(plan.id),
            },
            success_url=data.success_url,
            cancel_url=data.cancel_url,
        )

        return CheckoutSessionResult(checkout_url=result.checkout_url, session_id=result.session_id)
