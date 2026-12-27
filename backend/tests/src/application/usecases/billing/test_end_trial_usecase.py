from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from unittest.mock import MagicMock

import pytest

from src.application.errors.application.coded_error import CodedError
from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.errors.error_code import ErrorCode
from src.application.usecases.billing.end_trial_usecase import EndTrialUseCase


def _make_uow():
    session = MagicMock()
    uow = MagicMock()
    uow.__enter__ = MagicMock(return_value=session)
    uow.__exit__ = MagicMock(return_value=False)
    return uow, session


class TestEndTrialUseCase:
    def test_ends_trial_when_subscription_is_trialing(self, monkeypatch):
        org_repo = MagicMock()
        org_repo.first_membership_for_user.return_value = MagicMock(organization_id=uuid.uuid4())

        sub = MagicMock()
        sub.id = uuid.uuid4()
        sub.status = "trialing"
        sub.trial_end = datetime.now(UTC) + timedelta(days=3)
        sub.external_subscription_id = "sub_ext_1"
        sub_repo = MagicMock()
        sub_repo.find_active_for_org.return_value = sub

        provider = MagicMock()
        monkeypatch.setattr(
            "src.infra.gateways.payments.factory.get_payment_provider", lambda: provider
        )

        uow, session = _make_uow()
        usecase = EndTrialUseCase(org_repo, sub_repo, uow)
        result = usecase.execute(uuid.uuid4())

        assert result.status == "active"
        assert sub.status == "active"
        provider.end_trial.assert_called_once_with("sub_ext_1")
        session.add.assert_called_once()
        uow.__enter__.assert_called_once()
        uow.__exit__.assert_called_once()

    def test_raises_not_found_when_no_organization(self):
        org_repo = MagicMock()
        org_repo.first_membership_for_user.return_value = None
        uow, _ = _make_uow()
        usecase = EndTrialUseCase(org_repo, MagicMock(), uow)

        with pytest.raises(ResourceNotFound):
            usecase.execute(uuid.uuid4())

    def test_raises_not_found_when_no_active_subscription(self):
        org_repo = MagicMock()
        org_repo.first_membership_for_user.return_value = MagicMock(organization_id=uuid.uuid4())
        sub_repo = MagicMock()
        sub_repo.find_active_for_org.return_value = None
        uow, _ = _make_uow()
        usecase = EndTrialUseCase(org_repo, sub_repo, uow)

        with pytest.raises(ResourceNotFound):
            usecase.execute(uuid.uuid4())

    def test_raises_trial_not_active_when_status_not_trialing(self):
        org_repo = MagicMock()
        org_repo.first_membership_for_user.return_value = MagicMock(organization_id=uuid.uuid4())

        sub = MagicMock()
        sub.status = "active"
        sub.trial_end = None
        sub_repo = MagicMock()
        sub_repo.find_active_for_org.return_value = sub

        uow, _ = _make_uow()
        usecase = EndTrialUseCase(org_repo, sub_repo, uow)

        with pytest.raises(CodedError) as exc_info:
            usecase.execute(uuid.uuid4())
        assert exc_info.value.code == ErrorCode.TRIAL_NOT_ACTIVE
        assert exc_info.value.status_code == 409

    def test_raises_trial_not_active_when_trial_already_expired(self):
        org_repo = MagicMock()
        org_repo.first_membership_for_user.return_value = MagicMock(organization_id=uuid.uuid4())

        sub = MagicMock()
        sub.status = "trialing"
        sub.trial_end = datetime.now(UTC) - timedelta(days=1)
        sub_repo = MagicMock()
        sub_repo.find_active_for_org.return_value = sub

        uow, _ = _make_uow()
        usecase = EndTrialUseCase(org_repo, sub_repo, uow)

        with pytest.raises(CodedError) as exc_info:
            usecase.execute(uuid.uuid4())
        assert exc_info.value.code == ErrorCode.TRIAL_NOT_ACTIVE

    def test_propagates_payment_failed_error_from_provider(self, monkeypatch):
        org_repo = MagicMock()
        org_repo.first_membership_for_user.return_value = MagicMock(organization_id=uuid.uuid4())

        sub = MagicMock()
        sub.status = "trialing"
        sub.trial_end = datetime.now(UTC) + timedelta(days=3)
        sub.external_subscription_id = "sub_ext_1"
        sub_repo = MagicMock()
        sub_repo.find_active_for_org.return_value = sub

        provider = MagicMock()
        provider.end_trial.side_effect = CodedError(
            402, ErrorCode.PAYMENT_FAILED, "Payment failed ending trial"
        )
        monkeypatch.setattr(
            "src.infra.gateways.payments.factory.get_payment_provider", lambda: provider
        )

        uow, _ = _make_uow()
        usecase = EndTrialUseCase(org_repo, sub_repo, uow)

        with pytest.raises(CodedError) as exc_info:
            usecase.execute(uuid.uuid4())
        assert exc_info.value.code == ErrorCode.PAYMENT_FAILED
        assert exc_info.value.status_code == 402
        assert sub.status == "trialing"
