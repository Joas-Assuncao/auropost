"""CreatePortalSessionUseCase — POST /billing/portal-session."""

from __future__ import annotations

import uuid

from src.application.errors.application.resource_not_found import ResourceNotFound
from src.infra.database.repositories.organization_membership_repository import (
    OrganizationMembershipRepository,
)
from src.infra.database.repositories.subscription_repository import (
    SubscriptionRepository,
)
from src.kernel.di.injectable import injectable


@injectable
class CreatePortalSessionUseCase:
    def __init__(
        self,
        organization_membership_repository: OrganizationMembershipRepository,
        subscription_repository: SubscriptionRepository,
    ) -> None:
        self.organization_membership_repository = organization_membership_repository
        self.subscription_repository = subscription_repository

    def execute(self, user_id: uuid.UUID, return_url: str) -> str:
        from src.infra.gateways.payments.factory import get_payment_provider

        membership = self.organization_membership_repository.first_membership_for_user(user_id)
        if not membership:
            raise ResourceNotFound("organization not found")

        sub = self.subscription_repository.find_active_for_org(membership.organization_id)
        if not sub:
            raise ResourceNotFound("no active subscription found")

        provider = get_payment_provider()
        return provider.create_portal_session(
            customer_id=sub.external_customer_id,
            return_url=return_url,
        )
