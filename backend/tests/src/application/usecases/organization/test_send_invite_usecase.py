from __future__ import annotations

import uuid
from unittest.mock import MagicMock, patch

import pytest

from src.application.errors.application.conflict import Conflict
from src.application.errors.application.forbidden import Forbidden
from src.application.usecases.organization.send_invite_usecase import (
    INVITE_EXPIRY_DAYS,
    SendInviteInput,
    SendInviteUseCase,
)

_MOD = "src.application.usecases.organization.send_invite_usecase"


def _make_uow():
    uow = MagicMock()
    uow.__enter__ = MagicMock(return_value=MagicMock())
    uow.__exit__ = MagicMock(return_value=False)
    return uow


def _input(org_id: uuid.UUID, email: str = "Invited@Example.com") -> SendInviteInput:
    return SendInviteInput(org_id=str(org_id), email=email, account_id=str(uuid.uuid4()))


class TestSendInviteUseCase:
    def test_creates_invite_and_sends_email_after_commit(self):
        org_id = uuid.uuid4()
        repo = MagicMock()
        repo.find_member_by_email.return_value = None
        repo.find_open_by_email.return_value = None
        repo.add.side_effect = lambda inv: setattr(inv, "id", uuid.uuid4()) or inv
        repo.find_organization.return_value = MagicMock(name="Acme")
        repo.find_organization.return_value.name = "Acme"
        uow = _make_uow()

        with patch(f"{_MOD}.get_user_org_ids", return_value=[org_id]), \
                patch("src.infra.gateways.email.sender.send_organization_invite") as send:
            result = SendInviteUseCase(repo, uow).execute(_input(org_id))

        assert result.email == "invited@example.com"
        assert result.role == "manager"
        added = repo.add.call_args.args[0]
        assert added.email == "invited@example.com"
        assert added.organization_id == org_id
        send.assert_called_once()
        to_email, org_name, url, days = send.call_args.args
        assert (to_email, org_name, days) == ("invited@example.com", "Acme", INVITE_EXPIRY_DAYS)
        assert "/invite/" in url
        uow.__exit__.assert_called_once()

    def test_renews_existing_open_invite_instead_of_creating(self):
        org_id = uuid.uuid4()
        existing = MagicMock()
        existing.id = uuid.uuid4()
        old_hash = "old"
        existing.token_hash = old_hash
        repo = MagicMock()
        repo.find_member_by_email.return_value = None
        repo.find_open_by_email.return_value = existing
        repo.find_organization.return_value = None

        with patch(f"{_MOD}.get_user_org_ids", return_value=[org_id]), \
                patch("src.infra.gateways.email.sender.send_organization_invite"):
            result = SendInviteUseCase(repo, _make_uow()).execute(_input(org_id))

        repo.add.assert_not_called()
        assert existing.token_hash != old_hash
        assert result.id == existing.id

    def test_raises_forbidden_when_user_not_in_org(self):
        repo = MagicMock()

        with patch(f"{_MOD}.get_user_org_ids", return_value=[uuid.uuid4()]), \
                pytest.raises(Forbidden):
            SendInviteUseCase(repo, _make_uow()).execute(_input(uuid.uuid4()))

        repo.find_member_by_email.assert_not_called()

    def test_raises_conflict_when_email_already_member(self):
        org_id = uuid.uuid4()
        repo = MagicMock()
        repo.find_member_by_email.return_value = MagicMock()

        with patch(f"{_MOD}.get_user_org_ids", return_value=[org_id]), \
                patch("src.infra.gateways.email.sender.send_organization_invite") as send, \
                pytest.raises(Conflict):
            SendInviteUseCase(repo, _make_uow()).execute(_input(org_id))

        send.assert_not_called()

    def test_raises_forbidden_when_account_id_missing(self):
        with pytest.raises(Forbidden):
            SendInviteUseCase(MagicMock(), _make_uow()).execute(
                SendInviteInput(org_id=str(uuid.uuid4()), email="a@b.com", account_id="")
            )
