from __future__ import annotations

import uuid
from unittest.mock import MagicMock

import pytest

from src.application.errors.application.conflict import Conflict
from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.errors.http.bad_request import BadRequest
from src.application.usecases.billing.create_checkout_session_usecase import (
    CheckoutSessionInput,
    CreateCheckoutSessionUseCase,
)

_DATA = CheckoutSessionInput(
    plan_lookup_key="growth_monthly",
    success_url="https://app.example.com/success",
    cancel_url="https://app.example.com/cancel",
)


def _make_membership(org_id=None):
    m = MagicMock()
    m.organization_id = org_id or uuid.uuid4()
    return m


_UNSET = object()


def _make_deps(memberships=None, non_terminal_sub=None, plan=_UNSET, canceled_sub=None):
    org_repo = MagicMock()
    org_repo.list_memberships_for_user.return_value = memberships if memberships is not None else [_make_membership()]

    sub_repo = MagicMock()
    sub_repo.find_non_terminal_for_org.return_value = non_terminal_sub
    sub_repo.find_latest_canceled_for_org.return_value = canceled_sub

    plan_repo = MagicMock()
    plan_repo.find_by_lookup_key.return_value = MagicMock(id=uuid.uuid4()) if plan is _UNSET else plan

    return org_repo, sub_repo, plan_repo


class TestCreateCheckoutSessionUseCase:
    def test_creates_checkout_session_for_new_customer(self, monkeypatch):
        org_repo, sub_repo, plan_repo = _make_deps()
        provider = MagicMock()
        provider.create_customer.return_value = "cus_new"
        provider.create_checkout_session.return_value = MagicMock(
            checkout_url="https://checkout.stripe.com/x", session_id="sess_1"
        )
        monkeypatch.setattr(
            "src.infra.gateways.payments.factory.get_payment_provider", lambda: provider
        )

        usecase = CreateCheckoutSessionUseCase(org_repo, sub_repo, plan_repo)
        result = usecase.execute(uuid.uuid4(), "user@example.com", _DATA)

        assert result.checkout_url == "https://checkout.stripe.com/x"
        assert result.session_id == "sess_1"
        provider.create_customer.assert_called_once()

    def test_reuses_existing_stripe_customer_from_canceled_subscription(self, monkeypatch):
        canceled_sub = MagicMock(external_customer_id="cus_old")
        org_repo, sub_repo, plan_repo = _make_deps(canceled_sub=canceled_sub)
        provider = MagicMock()
        provider.customer_exists.return_value = True
        provider.create_checkout_session.return_value = MagicMock(
            checkout_url="https://checkout.stripe.com/x", session_id="sess_1"
        )
        monkeypatch.setattr(
            "src.infra.gateways.payments.factory.get_payment_provider", lambda: provider
        )

        usecase = CreateCheckoutSessionUseCase(org_repo, sub_repo, plan_repo)
        usecase.execute(uuid.uuid4(), "user@example.com", _DATA)

        provider.create_customer.assert_not_called()
        assert provider.create_checkout_session.call_args.kwargs["customer_id"] == "cus_old"

    def test_creates_new_customer_when_stale_customer_no_longer_exists(self, monkeypatch):
        canceled_sub = MagicMock(external_customer_id="cus_gone")
        org_repo, sub_repo, plan_repo = _make_deps(canceled_sub=canceled_sub)
        provider = MagicMock()
        provider.customer_exists.return_value = False
        provider.create_customer.return_value = "cus_new"
        provider.create_checkout_session.return_value = MagicMock(
            checkout_url="https://checkout.stripe.com/x", session_id="sess_1"
        )
        monkeypatch.setattr(
            "src.infra.gateways.payments.factory.get_payment_provider", lambda: provider
        )

        usecase = CreateCheckoutSessionUseCase(org_repo, sub_repo, plan_repo)
        usecase.execute(uuid.uuid4(), "user@example.com", _DATA)

        provider.create_customer.assert_called_once()
        assert provider.create_checkout_session.call_args.kwargs["customer_id"] == "cus_new"

    def test_raises_bad_request_when_user_has_no_organization(self):
        org_repo, sub_repo, plan_repo = _make_deps(memberships=[])
        usecase = CreateCheckoutSessionUseCase(org_repo, sub_repo, plan_repo)

        with pytest.raises(BadRequest):
            usecase.execute(uuid.uuid4(), "user@example.com", _DATA)

    def test_raises_conflict_when_user_has_multiple_organizations(self):
        org_repo, sub_repo, plan_repo = _make_deps(memberships=[_make_membership(), _make_membership()])
        usecase = CreateCheckoutSessionUseCase(org_repo, sub_repo, plan_repo)

        with pytest.raises(Conflict):
            usecase.execute(uuid.uuid4(), "user@example.com", _DATA)

    def test_raises_conflict_when_organization_already_has_active_subscription(self):
        org_repo, sub_repo, plan_repo = _make_deps(non_terminal_sub=MagicMock())
        usecase = CreateCheckoutSessionUseCase(org_repo, sub_repo, plan_repo)

        with pytest.raises(Conflict):
            usecase.execute(uuid.uuid4(), "user@example.com", _DATA)

    def test_raises_resource_not_found_when_plan_lookup_key_unknown(self):
        org_repo, sub_repo, plan_repo = _make_deps(plan=None)
        usecase = CreateCheckoutSessionUseCase(org_repo, sub_repo, plan_repo)

        with pytest.raises(ResourceNotFound):
            usecase.execute(uuid.uuid4(), "user@example.com", _DATA)
