"""EndTrialUseCase — POST /billing/subscription/end-trial."""

from __future__ import annotations

import logging
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime

from src.application.errors.application.coded_error import CodedError
from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.errors.error_code import ErrorCode
from src.infra.database.models.legacy.billing import (
    SubscriptionEvent,
    SubscriptionEventType,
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
class EndTrialResult:
    subscription_id: str
    status: str


@injectable
class EndTrialUseCase:
    def __init__(
        self,
        organization_membership_repository: OrganizationMembershipRepository,
        subscription_repository: SubscriptionRepository,
        uow: UnitOfWork,
    ) -> None:
        self.organization_membership_repository = organization_membership_repository
        self.subscription_repository = subscription_repository
        self.uow = uow

    def execute(self, user_id: uuid.UUID) -> EndTrialResult:
        from src.infra.gateways.payments.factory import get_payment_provider

        membership = self.organization_membership_repository.first_membership_for_user(user_id)
        if not membership:
            raise ResourceNotFound("organization not found")

        sub = self.subscription_repository.find_active_for_org(membership.organization_id)
        if not sub:
            raise ResourceNotFound("no active subscription found")

        now = datetime.now(UTC)
        if sub.status != "trialing" or not sub.trial_end or sub.trial_end <= now:
            raise CodedError(409, ErrorCode.TRIAL_NOT_ACTIVE, "trial is not currently active")

        provider = get_payment_provider()
        provider.end_trial(sub.external_subscription_id)

        logger.info("end_trial: sub=%s org=%s", sub.id, membership.organization_id)

        with self.uow as session:
            sub.status = "active"
            sub.trial_end = now
            session.add(
                SubscriptionEvent(
                    subscription_id=sub.id,
                    type=SubscriptionEventType.trial_ended.value,
                    data={"reason": "quota_limit_reached"},
                )
            )

        return EndTrialResult(subscription_id=str(sub.id), status=sub.status)
