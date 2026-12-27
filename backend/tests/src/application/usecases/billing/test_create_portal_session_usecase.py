from __future__ import annotations

import uuid
from unittest.mock import MagicMock

import pytest

from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.usecases.billing.create_portal_session_usecase import (
    CreatePortalSessionUseCase,
)


class TestCreatePortalSessionUseCase:
    def test_returns_portal_url_for_active_subscription(self, monkeypatch):
        org_repo = MagicMock()
        org_repo.first_membership_for_user.return_value = MagicMock(organization_id=uuid.uuid4())
        sub_repo = MagicMock()
        sub_repo.find_active_for_org.return_value = MagicMock(external_customer_id="cus_1")

        provider = MagicMock()
        provider.create_portal_session.return_value = "https://billing.stripe.com/p/1"
        monkeypatch.setattr(
            "src.infra.gateways.payments.factory.get_payment_provider", lambda: provider
        )

        usecase = CreatePortalSessionUseCase(org_repo, sub_repo)
        result = usecase.execute(uuid.uuid4(), "https://app.example.com/settings")

        assert result == "https://billing.stripe.com/p/1"
        provider.create_portal_session.assert_called_once_with(
            customer_id="cus_1", return_url="https://app.example.com/settings"
        )

    def test_raises_not_found_when_no_organization(self):
        org_repo = MagicMock()
        org_repo.first_membership_for_user.return_value = None
        usecase = CreatePortalSessionUseCase(org_repo, MagicMock())

        with pytest.raises(ResourceNotFound):
            usecase.execute(uuid.uuid4(), "https://app.example.com/settings")

    def test_raises_not_found_when_no_active_subscription(self):
        org_repo = MagicMock()
        org_repo.first_membership_for_user.return_value = MagicMock(organization_id=uuid.uuid4())
        sub_repo = MagicMock()
        sub_repo.find_active_for_org.return_value = None
        usecase = CreatePortalSessionUseCase(org_repo, sub_repo)

        with pytest.raises(ResourceNotFound):
            usecase.execute(uuid.uuid4(), "https://app.example.com/settings")
