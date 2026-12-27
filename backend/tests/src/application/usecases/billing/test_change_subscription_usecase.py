from __future__ import annotations

import uuid
from unittest.mock import MagicMock

import pytest

from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.usecases.billing.change_subscription_usecase import (
    ChangeSubscriptionUseCase,
)


def _make_uow():
    uow = MagicMock()
    uow.__enter__ = MagicMock(return_value=MagicMock())
    uow.__exit__ = MagicMock(return_value=False)
    return uow


class TestChangeSubscriptionUseCase:
    def test_changes_plan_and_commits_via_uow(self, monkeypatch):
        org_repo = MagicMock()
        org_repo.first_membership_for_user.return_value = MagicMock(organization_id=uuid.uuid4())

        sub = MagicMock()
        sub.id = uuid.uuid4()
        sub.plan_id = uuid.uuid4()
        sub.external_subscription_id = "sub_ext_1"
        sub_repo = MagicMock()
        sub_repo.find_active_for_org.return_value = sub

        new_plan = MagicMock()
        new_plan.id = uuid.uuid4()
        new_plan.name = "Scale"
        plan_repo = MagicMock()
        plan_repo.find_by_lookup_key.return_value = new_plan

        provider = MagicMock()
        monkeypatch.setattr(
            "src.infra.gateways.payments.factory.get_payment_provider", lambda: provider
        )

        uow = _make_uow()
        usecase = ChangeSubscriptionUseCase(org_repo, sub_repo, plan_repo, uow)
        result = usecase.execute(uuid.uuid4(), "scale_monthly")

        assert result.new_plan == "Scale"
        assert sub.plan_id == new_plan.id
        provider.change_subscription.assert_called_once_with(
            external_subscription_id="sub_ext_1", new_lookup_key="scale_monthly"
        )
        uow.__enter__.assert_called_once()
        uow.__exit__.assert_called_once()

    def test_raises_not_found_when_no_organization(self):
        org_repo = MagicMock()
        org_repo.first_membership_for_user.return_value = None
        usecase = ChangeSubscriptionUseCase(org_repo, MagicMock(), MagicMock(), _make_uow())

        with pytest.raises(ResourceNotFound):
            usecase.execute(uuid.uuid4(), "scale_monthly")

    def test_raises_not_found_when_no_active_subscription(self):
        org_repo = MagicMock()
        org_repo.first_membership_for_user.return_value = MagicMock(organization_id=uuid.uuid4())
        sub_repo = MagicMock()
        sub_repo.find_active_for_org.return_value = None
        usecase = ChangeSubscriptionUseCase(org_repo, sub_repo, MagicMock(), _make_uow())

        with pytest.raises(ResourceNotFound):
            usecase.execute(uuid.uuid4(), "scale_monthly")

    def test_raises_not_found_when_new_plan_lookup_key_unknown(self):
        org_repo = MagicMock()
        org_repo.first_membership_for_user.return_value = MagicMock(organization_id=uuid.uuid4())
        sub_repo = MagicMock()
        sub_repo.find_active_for_org.return_value = MagicMock()
        plan_repo = MagicMock()
        plan_repo.find_by_lookup_key.return_value = None
        usecase = ChangeSubscriptionUseCase(org_repo, sub_repo, plan_repo, _make_uow())

        with pytest.raises(ResourceNotFound):
            usecase.execute(uuid.uuid4(), "unknown_plan")
