"""Integração do entrypoint src/main/functions/billing/api.py (rota do webhook Stripe)."""

from __future__ import annotations

import base64
import json
from unittest.mock import MagicMock, patch

from sqlalchemy.orm import Session

from src.application.errors.http.bad_request import BadRequest
from src.kernel.di.registry import Registry

Registry.get_instance().register_factory(Session, MagicMock)

with patch("src.infra.database.session.init_session_factory"):
    from src.main.functions.billing.api import handler

_PROVIDER = "src.infra.gateways.payments.factory.get_payment_provider"
_PAYLOAD = json.dumps({"id": "evt_1", "type": "checkout.session.completed", "data": {"object": {}}})


def _event(body: str, is_base64: bool = False, signature: str = "t=1,v1=abc") -> dict:
    return {
        "requestContext": {"http": {"method": "POST", "path": "/billing/webhooks/stripe"}},
        "rawPath": "/billing/webhooks/stripe",
        "headers": {"Content-Type": "application/json", "Stripe-Signature": signature},
        "body": body,
        "isBase64Encoded": is_base64,
        "cookies": [],
        "pathParameters": None,
        "queryStringParameters": None,
    }


class TestStripeWebhookRoute:
    def test_forwards_exact_bytes_and_signature_to_provider(self):
        provider = MagicMock()

        with patch(_PROVIDER, return_value=provider):
            result = handler(_event(_PAYLOAD), None)

        assert result["statusCode"] == 200
        assert json.loads(result["body"]) == {"received": True}
        provider.process_webhook.assert_called_once_with(_PAYLOAD.encode(), "t=1,v1=abc")

    def test_decodes_base64_body_before_verifying(self):
        provider = MagicMock()
        encoded = base64.b64encode(_PAYLOAD.encode()).decode()

        with patch(_PROVIDER, return_value=provider):
            handler(_event(encoded, is_base64=True), None)

        assert provider.process_webhook.call_args.args[0] == _PAYLOAD.encode()

    def test_invalid_signature_returns_400(self):
        provider = MagicMock()
        provider.process_webhook.side_effect = BadRequest("Invalid Stripe signature: bad")

        with patch(_PROVIDER, return_value=provider):
            result = handler(_event(_PAYLOAD, signature="t=1,v1=bad"), None)

        assert result["statusCode"] == 400
        assert "signature" in json.loads(result["body"])["message"].lower()

    def test_is_public_route(self):
        provider = MagicMock()

        with patch(_PROVIDER, return_value=provider):
            result = handler(_event(_PAYLOAD), None)

        assert result["statusCode"] != 401
