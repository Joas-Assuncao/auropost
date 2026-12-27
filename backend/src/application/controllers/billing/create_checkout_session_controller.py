"""CreateCheckoutSessionController — POST /billing/checkout-session (privado)."""

from __future__ import annotations

from src.application.contracts.controller import Response, SyncController
from src.application.controllers.billing.schemas.checkout_session_body import (
    CheckoutSessionBody,
)
from src.application.services.authorization import require_user_id
from src.application.usecases.billing.create_checkout_session_usecase import (
    CheckoutSessionInput,
    CreateCheckoutSessionUseCase,
)
from src.kernel.di.injectable import injectable


@injectable
class CreateCheckoutSessionController(SyncController):
    requires_auth = True
    body_schema = CheckoutSessionBody

    def __init__(self, create_checkout_session_usecase: CreateCheckoutSessionUseCase) -> None:
        self.create_checkout_session_usecase = create_checkout_session_usecase

    def handle(self, body: CheckoutSessionBody, params, query, account_id, cookies=None) -> Response:
        user_id = require_user_id(account_id)
        result = self.create_checkout_session_usecase.execute(
            user_id,
            self.request.email or "",
            CheckoutSessionInput(
                plan_lookup_key=body.plan_lookup_key,
                success_url=body.success_url,
                cancel_url=body.cancel_url,
            ),
        )
        return Response(
            status_code=201,
            body={"checkout_url": result.checkout_url, "session_id": result.session_id},
        )
