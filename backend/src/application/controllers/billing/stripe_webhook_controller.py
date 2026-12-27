"""PaymentWebhookController — POST /billing/webhooks/stripe (público; assinatura verificada pelo provider).

A assinatura do Stripe é calculada sobre os bytes exatos do corpo: o controller
usa `request.raw_body` (já decodificado de base64 pelo adapter) sem re-serializar.
"""

from __future__ import annotations

from src.application.contracts.controller import Response, SyncController
from src.kernel.di.injectable import injectable


@injectable
class PaymentWebhookController(SyncController):
    requires_auth = False

    def handle(self, body, params, query, account_id, _cookies=None) -> Response:
        from src.infra.gateways.payments.factory import (
            get_payment_provider,  # noqa: PLC0415
        )

        payload = (self.request.raw_body or "").encode("utf-8")
        signature = self.request.headers.get("stripe-signature", "")
        get_payment_provider().process_webhook(payload, signature)
        return Response(status_code=200, body={"received": True})
