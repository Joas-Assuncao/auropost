"""Tests for StripePaymentProvider.customer_exists (via stripe_provider module)."""
from unittest.mock import MagicMock, patch

import stripe as _stripe

from src.infra.gateways.payments.stripe_provider import StripePaymentProvider


def _make_stripe_customer(deleted: bool = False):
    """Return a real StripeObject customer (no .get() on the object itself) to catch regression."""
    return _stripe.Customer.construct_from(
        {"id": "cus_stripe_test", "object": "customer", "deleted": deleted},
        key=None,
    )


class TestCustomerExists:
    def test_returns_true_when_customer_found(self):
        # Arrange
        mock_stripe = MagicMock()
        mock_stripe.Customer.retrieve.return_value = _make_stripe_customer(deleted=False)

        with patch("src.infra.gateways.payments.stripe_provider._get_stripe", return_value=mock_stripe):
            # Act
            result = StripePaymentProvider().customer_exists("cus_valid123")

        # Assert
        assert result is True
        mock_stripe.Customer.retrieve.assert_called_once_with("cus_valid123")

    def test_returns_false_when_customer_deleted(self):
        # Arrange
        mock_stripe = MagicMock()
        mock_stripe.Customer.retrieve.return_value = _make_stripe_customer(deleted=True)

        with patch("src.infra.gateways.payments.stripe_provider._get_stripe", return_value=mock_stripe):
            # Act
            result = StripePaymentProvider().customer_exists("cus_deleted123")

        # Assert
        assert result is False

    def test_returns_false_when_stripe_raises_invalid_request_error(self):
        # Arrange
        mock_stripe = MagicMock()
        mock_stripe.InvalidRequestError = _stripe.InvalidRequestError
        mock_stripe.Customer.retrieve.side_effect = _stripe.InvalidRequestError(
            "No such customer: 'cus_stale123'", param=None
        )

        with patch("src.infra.gateways.payments.stripe_provider._get_stripe", return_value=mock_stripe):
            # Act
            result = StripePaymentProvider().customer_exists("cus_stale123")

        # Assert
        assert result is False
