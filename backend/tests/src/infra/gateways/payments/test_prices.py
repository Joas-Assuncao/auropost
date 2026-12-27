"""Tests for StripePaymentProvider price resolution (via stripe_provider module)."""
from unittest.mock import MagicMock, patch

import pytest

from src.infra.gateways.payments.stripe_provider import (
    _resolve_price,
    clear_price_cache,
)


class TestResolvePrice:
    def setup_method(self):
        clear_price_cache()

    def test_returns_price_id_and_product_for_valid_lookup_key(self):
        # Arrange
        mock_product = MagicMock()
        mock_product.id = "prod_test"

        mock_price = MagicMock()
        mock_price.id = "price_test123"
        mock_price.product = mock_product

        mock_stripe = MagicMock()
        mock_stripe.Price.list.return_value.data = [mock_price]

        with patch("src.infra.gateways.payments.stripe_provider._get_stripe", return_value=mock_stripe):
            # Act
            result = _resolve_price("starter_monthly")

        # Assert
        assert result["price_id"] == "price_test123"
        assert result["product"] is mock_product

    def test_raises_value_error_when_lookup_key_not_found(self):
        # Arrange
        mock_stripe = MagicMock()
        mock_stripe.Price.list.return_value.data = []

        with patch("src.infra.gateways.payments.stripe_provider._get_stripe", return_value=mock_stripe), pytest.raises(ValueError, match="No active Stripe price found"):
        # Act / Assert
            _resolve_price("nonexistent_key")

    def test_caches_result_after_first_call(self):
        # Arrange
        mock_product = MagicMock()
        mock_price = MagicMock()
        mock_price.id = "price_cached"
        mock_price.product = mock_product

        mock_stripe = MagicMock()
        mock_stripe.Price.list.return_value.data = [mock_price]

        with patch("src.infra.gateways.payments.stripe_provider._get_stripe", return_value=mock_stripe):
            # Act
            _resolve_price("growth_monthly")
            _resolve_price("growth_monthly")

        # Assert — called only once despite two calls
        assert mock_stripe.Price.list.call_count == 1
