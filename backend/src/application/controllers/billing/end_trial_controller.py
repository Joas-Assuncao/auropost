"""EndTrialController — POST /billing/subscription/end-trial (privado)."""

from __future__ import annotations

from src.application.contracts.controller import Response, SyncController
from src.application.services.authorization import require_user_id
from src.application.usecases.billing.end_trial_usecase import EndTrialUseCase
from src.kernel.di.injectable import injectable


@injectable
class EndTrialController(SyncController):
    requires_auth = True

    def __init__(self, end_trial_usecase: EndTrialUseCase) -> None:
        self.end_trial_usecase = end_trial_usecase

    def handle(self, body, params, query, account_id, cookies=None) -> Response:
        user_id = require_user_id(account_id)
        result = self.end_trial_usecase.execute(user_id)
        return Response(
            status_code=200,
            body={"subscription_id": result.subscription_id, "status": result.status},
        )
