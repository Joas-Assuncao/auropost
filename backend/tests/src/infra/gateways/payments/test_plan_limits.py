"""Tests for StripePaymentProvider.get_plan_limits (via stripe_provider module)."""
from unittest.mock import MagicMock, patch

import stripe as _stripe

from src.infra.gateways.payments.stripe_provider import (
    StripePaymentProvider,
    _limits_cache,
)


def _make_product(metadata: dict) -> MagicMock:
    p = MagicMock()
    p.id = "prod_test"
    p.metadata = metadata
    return p


def _make_stripe_product(metadata: dict):
    """Return a real StripeObject product (no .get() on metadata) to catch regression."""
    product = _stripe.Product.construct_from(
        {"id": "prod_stripe_test", "object": "product", "metadata": metadata},
        key=None,
    )
    return product


class TestGetPlanLimits:
    def setup_method(self):
        _limits_cache.clear()

    def test_returns_limits_from_product_metadata(self):
        # Arrange
        product = _make_product({
            "posts_per_month": "8",
            "emails_per_month": "2",
            "blog_articles_per_month": "0",
            "max_workspaces": "1",
            "max_team_members": "2",
            "competitors": "1",
        })

        with patch("src.infra.gateways.payments.stripe_provider._resolve_price", return_value={"price_id": "price_test", "product": product}):
            # Act
            limits = StripePaymentProvider().get_plan_limits("starter_monthly")

        # Assert
        assert limits["posts_per_month"] == 8
        assert limits["emails_per_month"] == 2
        assert limits["max_team_members"] == 2

    def test_defaults_missing_keys_to_zero(self):
        # Arrange
        product = _make_product({"posts_per_month": "12"})

        with patch("src.infra.gateways.payments.stripe_provider._resolve_price", return_value={"price_id": "price_test", "product": product}):
            # Act
            limits = StripePaymentProvider().get_plan_limits("growth_monthly")

        # Assert
        assert limits["posts_per_month"] == 12
        assert limits["emails_per_month"] == 0
        assert limits["max_workspaces"] == 0

    def test_cache_expires_after_ttl(self):
        # Arrange
        product = _make_product({"posts_per_month": "28"})
        mock_resolve = MagicMock(return_value={"price_id": "price_test", "product": product})

        with patch("src.infra.gateways.payments.stripe_provider._resolve_price", mock_resolve), patch("src.infra.gateways.payments.stripe_provider.time.monotonic", side_effect=[0.0, 0.0, 61.0, 61.0]):
            provider = StripePaymentProvider()
            # first call loads cache
            provider.get_plan_limits("scale_monthly")
            # second call hits cache (same monotonic window)
            provider.get_plan_limits("scale_monthly")
            # third call: TTL expired, re-fetches
            provider.get_plan_limits("scale_monthly")

        # Assert — resolved twice (initial load + after TTL expiry)
        assert mock_resolve.call_count == 2

    def test_all_limit_keys_present_in_result(self):
        # Arrange
        product = _make_product({})

        with patch("src.infra.gateways.payments.stripe_provider._resolve_price", return_value={"price_id": "price_test", "product": product}):
            # Act
            limits = StripePaymentProvider().get_plan_limits("starter_yearly")

        # Assert
        expected_keys = {"posts_per_month", "emails_per_month", "blog_articles_per_month", "max_workspaces", "max_team_members", "competitors"}
        assert expected_keys == set(limits.keys())

    def test_returns_limits_when_metadata_is_stripe_object(self):
        # Regression: StripeObject has no .get() — _to_dict must convert it before access
        product = _make_stripe_product({
            "posts_per_month": "5",
            "emails_per_month": "3",
            "blog_articles_per_month": "1",
            "max_workspaces": "2",
            "max_team_members": "5",
            "competitors": "0",
        })

        with patch("src.infra.gateways.payments.stripe_provider._resolve_price", return_value={"price_id": "price_test", "product": product}):
            # Act
            limits = StripePaymentProvider().get_plan_limits("growth_monthly")

        # Assert
        assert limits["posts_per_month"] == 5
        assert limits["emails_per_month"] == 3
        assert limits["max_workspaces"] == 2
