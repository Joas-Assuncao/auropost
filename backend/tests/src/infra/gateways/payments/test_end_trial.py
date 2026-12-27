"""Tests for StripePaymentProvider.end_trial (via stripe_provider module)."""
from unittest.mock import MagicMock, patch

import pytest
import stripe as _stripe

from src.application.errors.application.coded_error import CodedError
from src.application.errors.error_code import ErrorCode
from src.application.errors.http.bad_request import BadRequest
from src.infra.gateways.payments.stripe_provider import StripePaymentProvider


class TestEndTrial:
    def test_modifies_subscription_with_trial_end_now(self):
        mock_stripe = MagicMock()

        with patch("src.infra.gateways.payments.stripe_provider._get_stripe", return_value=mock_stripe):
            StripePaymentProvider().end_trial("sub_ext_1")

        mock_stripe.Subscription.modify.assert_called_once_with("sub_ext_1", trial_end="now")

    def test_raises_payment_failed_on_card_error(self):
        mock_stripe = MagicMock()
        mock_stripe.CardError = _stripe.CardError
        mock_stripe.InvalidRequestError = _stripe.InvalidRequestError
        mock_stripe.Subscription.modify.side_effect = _stripe.CardError(
            "Your card was declined.", param=None, code="card_declined"
        )

        with (
            patch("src.infra.gateways.payments.stripe_provider._get_stripe", return_value=mock_stripe),
            pytest.raises(CodedError) as exc_info,
        ):
            StripePaymentProvider().end_trial("sub_ext_1")

        assert exc_info.value.code == ErrorCode.PAYMENT_FAILED
        assert exc_info.value.status_code == 402

    def test_raises_bad_request_on_invalid_request_error(self):
        mock_stripe = MagicMock()
        mock_stripe.CardError = _stripe.CardError
        mock_stripe.InvalidRequestError = _stripe.InvalidRequestError
        mock_stripe.Subscription.modify.side_effect = _stripe.InvalidRequestError(
            "No such subscription", param=None
        )

        with (
            patch("src.infra.gateways.payments.stripe_provider._get_stripe", return_value=mock_stripe),
            pytest.raises(BadRequest),
        ):
            StripePaymentProvider().end_trial("sub_ext_1")
