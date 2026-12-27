"""GetSubscriptionController — GET /billing/subscription (privado)."""

from __future__ import annotations

from src.application.contracts.controller import Response, SyncController
from src.application.services.authorization import require_user_id
from src.application.usecases.billing.get_subscription_usecase import (
    GetSubscriptionUseCase,
)
from src.kernel.di.injectable import injectable


@injectable
class GetSubscriptionController(SyncController):
    requires_auth = True

    def __init__(self, get_subscription_usecase: GetSubscriptionUseCase) -> None:
        self.get_subscription_usecase = get_subscription_usecase

    def handle(self, body, params, query, account_id, cookies=None) -> Response:
        user_id = require_user_id(account_id)
        result = self.get_subscription_usecase.execute(user_id)

        subscription = None
        if result.subscription:
            subscription = {
                "id": result.subscription.id,
                "plan_id": result.subscription.plan_id,
                "plan_name": result.subscription.plan_name,
                "lookup_key": result.subscription.lookup_key,
                "status": result.subscription.status,
                "current_period_end": result.subscription.current_period_end.isoformat(),
                "trial_end": result.subscription.trial_end.isoformat() if result.subscription.trial_end else None,
                "cancel_at_period_end": result.subscription.cancel_at_period_end,
                "cancel_at": result.subscription.cancel_at.isoformat() if result.subscription.cancel_at else None,
            }

        quota = None
        if result.quota:
            quota = {
                "used": result.quota.used,
                "quota": result.quota.quota,
                "remaining": result.quota.remaining,
                "period_start": result.quota.period_start,
                "period_end": result.quota.period_end,
                "is_trial": result.quota.is_trial,
                "is_blocked": result.quota.is_blocked,
            }

        return Response(status_code=200, body={"subscription": subscription, "quota": quota})
