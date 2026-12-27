"""ChangeSubscriptionController — POST /billing/subscription/change (privado)."""

from __future__ import annotations

from src.application.contracts.controller import Response, SyncController
from src.application.controllers.billing.schemas.subscription_change_body import (
    SubscriptionChangeBody,
)
from src.application.services.authorization import require_user_id
from src.application.usecases.billing.change_subscription_usecase import (
    ChangeSubscriptionUseCase,
)
from src.kernel.di.injectable import injectable


@injectable
class ChangeSubscriptionController(SyncController):
    requires_auth = True
    body_schema = SubscriptionChangeBody

    def __init__(self, change_subscription_usecase: ChangeSubscriptionUseCase) -> None:
        self.change_subscription_usecase = change_subscription_usecase

    def handle(self, body: SubscriptionChangeBody, params, query, account_id, cookies=None) -> Response:
        user_id = require_user_id(account_id)
        result = self.change_subscription_usecase.execute(user_id, body.plan_lookup_key)
        return Response(
            status_code=200,
            body={"subscription_id": result.subscription_id, "new_plan": result.new_plan},
        )
