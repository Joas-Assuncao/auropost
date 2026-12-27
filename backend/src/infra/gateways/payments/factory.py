"""Factory for PaymentProvider. Select provider via PAYMENT_PROVIDER env var."""
from __future__ import annotations

import os

from src.infra.gateways.payments.base import PaymentProvider


def get_payment_provider() -> PaymentProvider:
    provider = os.environ.get("PAYMENT_PROVIDER", "stripe").lower()
    if provider == "stripe":
        from src.infra.gateways.payments.stripe_provider import StripePaymentProvider
        return StripePaymentProvider()
    raise ValueError(f"Unknown PAYMENT_PROVIDER: '{provider}'. Valid values: stripe")
