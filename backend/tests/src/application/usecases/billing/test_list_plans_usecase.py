from __future__ import annotations

import uuid
from unittest.mock import MagicMock

from src.application.usecases.billing.list_plans_usecase import ListPlansUseCase


def _make_plan(
    name: str,
    price_monthly: float,
    lookup_monthly: str,
    lookup_yearly: str,
    price_yearly: float | None = None,
) -> MagicMock:
    plan = MagicMock()
    plan.id = uuid.uuid4()
    plan.name = name
    plan.price_monthly = price_monthly
    plan.price_yearly = price_yearly if price_yearly is not None else price_monthly * 10
    plan.lookup_key_monthly = lookup_monthly
    plan.lookup_key_yearly = lookup_yearly
    return plan


def _make_provider(limits: dict, prices: dict, errors: set | None = None) -> MagicMock:
    errors = errors or set()

    def _get_price_amount(key: str) -> float:
        if key in errors:
            raise ValueError(f"No active Stripe price found for lookup_key='{key}'")
        return prices.get(key, 0.0)

    provider = MagicMock()
    provider.get_plan_limits.return_value = limits
    provider.get_price_amount.side_effect = _get_price_amount
    return provider


_ZERO_LIMITS = {
    "posts_per_month": 0,
    "emails_per_month": 0,
    "blog_articles_per_month": 0,
    "max_workspaces": 0,
    "max_team_members": 0,
    "competitors": 0,
}


class TestListPlansUseCase:
    def test_returns_plans_with_prices_and_limits(self, monkeypatch):
        # Arrange
        plan = _make_plan("Growth", 1197.0, "growth_monthly", "growth_yearly", price_yearly=11970.0)
        repository = MagicMock()
        repository.list_all.return_value = [plan]

        provider = _make_provider(
            {**_ZERO_LIMITS, "posts_per_month": 8},
            {"growth_monthly": 1197.0, "growth_yearly": 11970.0},
        )
        monkeypatch.setattr(
            "src.infra.gateways.payments.factory.get_payment_provider", lambda: provider
        )

        usecase = ListPlansUseCase(billing_plan_repository=repository)

        # Act
        result = usecase.execute()

        # Assert
        assert len(result) == 1
        assert result[0]["name"] == "Growth"
        assert result[0]["price_monthly"] == 1197.0
        assert result[0]["price_yearly"] == 11970.0
        assert result[0]["limits"]["posts_per_month"] == 8

    def test_falls_back_to_db_price_when_stripe_lookup_fails(self, monkeypatch):
        # Arrange — Stripe unreachable/lookup_key stale for the monthly price
        plan = _make_plan("Growth", 1197.0, "growth_monthly", "growth_yearly", price_yearly=11970.0)
        repository = MagicMock()
        repository.list_all.return_value = [plan]

        provider = _make_provider(
            _ZERO_LIMITS, {"growth_yearly": 11970.0}, errors={"growth_monthly"}
        )
        monkeypatch.setattr(
            "src.infra.gateways.payments.factory.get_payment_provider", lambda: provider
        )

        usecase = ListPlansUseCase(billing_plan_repository=repository)

        # Act
        result = usecase.execute()

        # Assert — falls back to the DB-cached value instead of 0.0
        assert result[0]["price_monthly"] == 1197.0
        assert result[0]["price_yearly"] == 11970.0

    def test_returns_empty_list_when_no_plans(self, monkeypatch):
        # Arrange
        repository = MagicMock()
        repository.list_all.return_value = []

        provider = _make_provider(_ZERO_LIMITS, {})
        monkeypatch.setattr(
            "src.infra.gateways.payments.factory.get_payment_provider", lambda: provider
        )

        usecase = ListPlansUseCase(billing_plan_repository=repository)

        # Act
        result = usecase.execute()

        # Assert
        assert result == []
