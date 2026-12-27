import uuid
from datetime import UTC, datetime
from unittest.mock import MagicMock, patch

import pytest
import stripe as stripe_sdk

from src.application.errors.http.bad_request import BadRequest
from src.infra.gateways.payments.stripe_provider import (
    _WEBHOOK_HANDLERS,
    StripePaymentProvider,
    _on_checkout_completed,
    _on_invoice_paid,
    _on_price_updated,
    _on_product_updated,
    _on_subscription_deleted,
    _on_subscription_updated,
)


def _make_event(event_id: str, event_type: str, obj: dict) -> dict:
    return {"id": event_id, "type": event_type, "data": {"object": obj}}


def _make_subscription_obj(sub_id: str = "sub_test", status: str = "trialing") -> dict:
    now = int(datetime(2026, 1, 1, tzinfo=UTC).timestamp())
    return {
        "id": sub_id,
        "status": status,
        "current_period_start": now,
        "current_period_end": now + 2592000,
        "metadata": {"organization_id": str(uuid.uuid4()), "plan_id": str(uuid.uuid4())},
    }


class TestProcessWebhook:
    def test_raises_400_on_invalid_signature(self):
        # Arrange
        import stripe

        provider = StripePaymentProvider()

        with patch("src.infra.gateways.payments.stripe_provider._stripe.Webhook.construct_event", side_effect=stripe.SignatureVerificationError("bad", "hdr")), pytest.raises(BadRequest) as exc_info:
        # Act / Assert
            provider.process_webhook(b'{"id":"evt_test"}', "bad_sig")

        assert exc_info.value.status_code == 400
        assert "signature" in exc_info.value.message.lower()


class TestWebhookHandlers:
    def test_known_events_are_registered(self):
        # All expected event types must have a handler registered
        expected = {
            "checkout.session.completed",
            "customer.subscription.updated",
            "customer.subscription.deleted",
            "customer.subscription.trial_will_end",
            "invoice.paid",
            "invoice.payment_failed",
            "product.updated",
            "price.updated",
            "price.created",
        }
        assert expected.issubset(set(_WEBHOOK_HANDLERS.keys()))

    def test_ignores_unknown_event_type(self):
        # Arrange — unknown event type should not be in handlers
        assert _WEBHOOK_HANDLERS.get("some.unknown.event") is None


class TestOnCheckoutCompleted:
    def test_creates_subscription_on_checkout_completed(self):
        # Arrange
        org_id = uuid.uuid4()
        plan_id = uuid.uuid4()
        ext_sub_id = "sub_test123"

        event = _make_event(
            "evt_checkout_1",
            "checkout.session.completed",
            {
                "subscription": ext_sub_id,
                "customer": "cus_test",
                "metadata": {"organization_id": str(org_id), "plan_id": str(plan_id)},
            },
        )

        sub_obj = _make_subscription_obj(ext_sub_id)

        mock_session = MagicMock()
        mock_session.__enter__ = MagicMock(return_value=mock_session)
        mock_session.__exit__ = MagicMock(return_value=False)
        mock_session.query.return_value.filter.return_value.first.return_value = None

        with (
            patch("src.infra.gateways.payments.stripe_provider.get_session", return_value=mock_session),
            patch("src.infra.gateways.payments.stripe_provider._is_duplicate_event", return_value=False),
            patch("src.infra.gateways.payments.stripe_provider._get_stripe") as mock_get_stripe,
        ):
            mock_stripe = MagicMock()
            mock_stripe.Subscription.retrieve.return_value = sub_obj
            mock_get_stripe.return_value = mock_stripe

            # Act
            _on_checkout_completed(event)

        # Assert
        mock_session.add.assert_called()

    def test_is_idempotent_for_duplicate_event(self):
        # Arrange
        event = _make_event(
            "evt_dup_1",
            "checkout.session.completed",
            {"subscription": "sub_dup", "customer": "cus_test", "metadata": {}},
        )

        mock_session = MagicMock()
        mock_session.__enter__ = MagicMock(return_value=mock_session)
        mock_session.__exit__ = MagicMock(return_value=False)

        with (
            patch("src.infra.gateways.payments.stripe_provider.get_session", return_value=mock_session),
            patch("src.infra.gateways.payments.stripe_provider._is_duplicate_event", return_value=True),
        ):
            # Act
            _on_checkout_completed(event)

        # Assert — nothing added to DB
        mock_session.add.assert_not_called()


class TestOnSubscriptionUpdated:
    def test_updates_status_and_period(self):
        # Arrange
        ext_sub_id = "sub_update_test"
        sub_obj = _make_subscription_obj(ext_sub_id, status="active")
        event = _make_event("evt_upd_1", "customer.subscription.updated", sub_obj)

        mock_sub = MagicMock()
        mock_sub.id = uuid.uuid4()

        mock_session = MagicMock()
        mock_session.__enter__ = MagicMock(return_value=mock_session)
        mock_session.__exit__ = MagicMock(return_value=False)
        mock_session.query.return_value.filter.return_value.first.return_value = mock_sub

        with (
            patch("src.infra.gateways.payments.stripe_provider.get_session", return_value=mock_session),
            patch("src.infra.gateways.payments.stripe_provider._is_duplicate_event", return_value=False),
        ):
            # Act
            _on_subscription_updated(event)

        # Assert
        assert mock_sub.status == "active"
        mock_session.add.assert_called_once()

    def test_persists_scheduled_cancellation(self):
        # Arrange
        ext_sub_id = "sub_cancel_test"
        sub_obj = _make_subscription_obj(ext_sub_id, status="active")
        cancel_at_ts = int(datetime(2026, 2, 1, tzinfo=UTC).timestamp())
        sub_obj["cancel_at_period_end"] = True
        sub_obj["cancel_at"] = cancel_at_ts
        event = _make_event("evt_upd_cancel", "customer.subscription.updated", sub_obj)

        mock_sub = MagicMock()
        mock_sub.id = uuid.uuid4()

        mock_session = MagicMock()
        mock_session.__enter__ = MagicMock(return_value=mock_session)
        mock_session.__exit__ = MagicMock(return_value=False)
        mock_session.query.return_value.filter.return_value.first.return_value = mock_sub

        with (
            patch("src.infra.gateways.payments.stripe_provider.get_session", return_value=mock_session),
            patch("src.infra.gateways.payments.stripe_provider._is_duplicate_event", return_value=False),
        ):
            # Act
            _on_subscription_updated(event)

        # Assert
        assert mock_sub.cancel_at_period_end is True
        assert mock_sub.cancel_at == datetime.fromtimestamp(cancel_at_ts, tz=UTC)

    def test_clears_scheduled_cancellation_on_reactivation(self):
        # Arrange — no cancel_at_period_end/cancel_at in the payload means it was reactivated
        ext_sub_id = "sub_reactivate_test"
        sub_obj = _make_subscription_obj(ext_sub_id, status="active")
        event = _make_event("evt_upd_reactivate", "customer.subscription.updated", sub_obj)

        mock_sub = MagicMock()
        mock_sub.id = uuid.uuid4()
        mock_sub.cancel_at_period_end = True
        mock_sub.cancel_at = datetime(2026, 2, 1, tzinfo=UTC)

        mock_session = MagicMock()
        mock_session.__enter__ = MagicMock(return_value=mock_session)
        mock_session.__exit__ = MagicMock(return_value=False)
        mock_session.query.return_value.filter.return_value.first.return_value = mock_sub

        with (
            patch("src.infra.gateways.payments.stripe_provider.get_session", return_value=mock_session),
            patch("src.infra.gateways.payments.stripe_provider._is_duplicate_event", return_value=False),
        ):
            # Act
            _on_subscription_updated(event)

        # Assert
        assert mock_sub.cancel_at_period_end is False
        assert mock_sub.cancel_at is None


class TestOnSubscriptionDeleted:
    def test_marks_subscription_as_canceled(self):
        # Arrange
        ext_sub_id = "sub_del_test"
        sub_obj = _make_subscription_obj(ext_sub_id)
        event = _make_event("evt_del_1", "customer.subscription.deleted", sub_obj)

        mock_sub = MagicMock()
        mock_sub.id = uuid.uuid4()

        mock_session = MagicMock()
        mock_session.__enter__ = MagicMock(return_value=mock_session)
        mock_session.__exit__ = MagicMock(return_value=False)
        mock_session.query.return_value.filter.return_value.first.return_value = mock_sub

        with (
            patch("src.infra.gateways.payments.stripe_provider.get_session", return_value=mock_session),
            patch("src.infra.gateways.payments.stripe_provider._is_duplicate_event", return_value=False),
        ):
            # Act
            _on_subscription_deleted(event)

        # Assert
        assert mock_sub.status == "canceled"
        mock_session.add.assert_called_once()


class TestOnInvoicePaid:
    def test_records_payment_succeeded_event_with_new_invoice_format(self):
        # Arrange — invoice.subscription moved to invoice.parent.subscription_details.subscription
        ext_sub_id = "sub_invoice_test"
        invoice = {
            "id": "in_test123",
            "parent": {"subscription_details": {"subscription": ext_sub_id}},
        }
        event = _make_event("evt_inv_1", "invoice.paid", invoice)

        mock_sub = MagicMock()
        mock_sub.id = uuid.uuid4()

        mock_session = MagicMock()
        mock_session.__enter__ = MagicMock(return_value=mock_session)
        mock_session.__exit__ = MagicMock(return_value=False)
        mock_session.query.return_value.filter.return_value.first.return_value = mock_sub

        with (
            patch("src.infra.gateways.payments.stripe_provider.get_session", return_value=mock_session),
            patch("src.infra.gateways.payments.stripe_provider._is_duplicate_event", return_value=False),
        ):
            # Act
            _on_invoice_paid(event)

        # Assert
        mock_session.add.assert_called_once()

    def test_skips_when_invoice_has_no_subscription_in_either_format(self):
        # Arrange
        invoice = {"id": "in_no_sub", "parent": None}
        event = _make_event("evt_inv_2", "invoice.paid", invoice)

        mock_session = MagicMock()

        with patch("src.infra.gateways.payments.stripe_provider.get_session", return_value=mock_session):
            # Act
            _on_invoice_paid(event)

        # Assert
        mock_session.assert_not_called()


class TestOnProductUpdated:
    def test_swallows_invalid_request_error_and_does_not_raise(self):
        # Arrange — Stripe raises InvalidRequestError when the product doesn't exist
        event = _make_event("evt_prod_1", "product.updated", {"id": "prod_missing", "name": "Ghost"})

        with patch("src.infra.gateways.payments.stripe_provider._get_stripe") as mock_get_stripe:
            mock_stripe = MagicMock()
            mock_stripe.InvalidRequestError = stripe_sdk.InvalidRequestError
            mock_stripe.Price.list.side_effect = stripe_sdk.InvalidRequestError("No such product", param=None)
            mock_get_stripe.return_value = mock_stripe

            with patch("src.infra.gateways.payments.stripe_provider.get_session") as mock_get_session:
                # Act
                _on_product_updated(event)

                # Assert — no DB session was ever opened
                mock_get_session.assert_not_called()


class TestOnPriceUpdated:
    def _plan_with_lookup_keys(self, monthly_key: str | None, yearly_key: str | None):
        plan = MagicMock()
        plan.lookup_key_monthly = monthly_key
        plan.lookup_key_yearly = yearly_key
        plan.price_monthly = 100
        plan.price_yearly = 1000
        return plan

    def test_updates_price_monthly_when_lookup_key_matches_monthly(self):
        # Arrange
        plan = self._plan_with_lookup_keys("starter_monthly", "starter_yearly")
        event = _make_event(
            "evt_price_1", "price.updated", {"id": "price_1", "lookup_key": "starter_monthly", "unit_amount": 3990}
        )

        mock_session = MagicMock()
        mock_session.__enter__ = MagicMock(return_value=mock_session)
        mock_session.__exit__ = MagicMock(return_value=False)
        mock_session.query.return_value.filter.return_value.first.return_value = plan

        with patch("src.infra.gateways.payments.stripe_provider.get_session", return_value=mock_session):
            # Act
            _on_price_updated(event)

        # Assert
        assert float(plan.price_monthly) == 39.9
        assert plan.price_yearly == 1000

    def test_updates_price_yearly_without_touching_monthly(self):
        # Arrange
        plan = self._plan_with_lookup_keys("starter_monthly", "starter_yearly")
        event = _make_event(
            "evt_price_2", "price.updated", {"id": "price_2", "lookup_key": "starter_yearly", "unit_amount": 39900}
        )

        mock_session = MagicMock()
        mock_session.__enter__ = MagicMock(return_value=mock_session)
        mock_session.__exit__ = MagicMock(return_value=False)
        mock_session.query.return_value.filter.return_value.first.return_value = plan

        with patch("src.infra.gateways.payments.stripe_provider.get_session", return_value=mock_session):
            # Act
            _on_price_updated(event)

        # Assert
        assert plan.price_yearly == 399.0
        assert plan.price_monthly == 100

    def test_skips_when_price_has_no_lookup_key(self):
        # Arrange
        event = _make_event("evt_price_3", "price.updated", {"id": "price_3", "unit_amount": 3990})

        with patch("src.infra.gateways.payments.stripe_provider.get_session") as mock_get_session:
            # Act
            _on_price_updated(event)

            # Assert — no DB session was ever opened
            mock_get_session.assert_not_called()
