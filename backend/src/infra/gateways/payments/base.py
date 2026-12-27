"""Abstract interface for payment providers.

To add a new provider (e.g. MercadoPago):
  1. Implement PaymentProvider in shared/payments/mercadopago_provider.py
  2. Register it in shared/payments/factory.py
  3. Set PAYMENT_PROVIDER=mercadopago in env
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime


@dataclass
class CheckoutResult:
    checkout_url: str
    session_id: str


@dataclass
class TrialSubscriptionResult:
    external_subscription_id: str
    status: str
    trial_end: datetime
    current_period_start: datetime
    current_period_end: datetime


class PaymentProvider(ABC):
    @abstractmethod
    def create_customer(self, email: str, metadata: dict) -> str:
        """Create a customer and return the provider's external customer ID."""

    @abstractmethod
    def customer_exists(self, customer_id: str) -> bool:
        """Return whether the given external customer ID still exists on the provider."""

    @abstractmethod
    def create_checkout_session(
        self,
        customer_id: str,
        lookup_key: str,
        trial_days: int,
        metadata: dict,
        success_url: str,
        cancel_url: str,
    ) -> CheckoutResult:
        """Create a checkout/payment session and return redirect URL + session ID."""

    @abstractmethod
    def create_trial_subscription(
        self,
        customer_id: str,
        lookup_key: str,
        trial_days: int,
        metadata: dict,
    ) -> TrialSubscriptionResult:
        """Create a trialing subscription without requiring a payment method upfront."""

    @abstractmethod
    def create_portal_session(self, customer_id: str, return_url: str) -> str:
        """Create a customer self-service portal session and return the URL."""

    @abstractmethod
    def change_subscription(self, external_subscription_id: str, new_lookup_key: str) -> None:
        """Upgrade or downgrade an active subscription to a different plan."""

    @abstractmethod
    def end_trial(self, external_subscription_id: str) -> None:
        """End an active trial immediately, triggering invoicing for the plan."""

    @abstractmethod
    def process_webhook(self, payload: bytes, signature: str) -> None:
        """Verify, parse, and handle an inbound provider webhook."""

    @abstractmethod
    def get_plan_limits(self, lookup_key: str) -> dict[str, int]:
        """Return plan feature limits keyed by limit name (e.g. posts_per_month)."""

    @abstractmethod
    def get_price_amount(self, lookup_key: str) -> float:
        """Return the plan price in major currency units (e.g. BRL reais)."""

    @abstractmethod
    def get_product_name(self, lookup_key: str) -> str:
        """Return the product name associated with a price lookup_key."""
