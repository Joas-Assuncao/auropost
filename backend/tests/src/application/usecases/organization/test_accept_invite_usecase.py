from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from unittest.mock import MagicMock, patch

import pytest

from src.application.errors.application.conflict import Conflict
from src.application.errors.application.forbidden import Forbidden
from src.application.errors.application.gone import Gone
from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.usecases.organization.accept_invite_usecase import (
    AcceptInviteInput,
    AcceptInviteUseCase,
)

_MOD = "src.application.usecases.organization.accept_invite_usecase"


def _make_uow():
    uow = MagicMock()
    uow.__enter__ = MagicMock(return_value=MagicMock())
    uow.__exit__ = MagicMock(return_value=False)
    return uow


def _invite(**overrides):
    inv = MagicMock()
    inv.email = "Invited@Example.com"
    inv.role = "manager"
    inv.organization_id = uuid.uuid4()
    inv.expires_at = datetime.now(UTC) + timedelta(days=1)
    inv.revoked_at = None
    inv.accepted_at = None
    for k, v in overrides.items():
        setattr(inv, k, v)
    return inv


def _user(email: str = "invited@example.com"):
    user = MagicMock()
    user.id = uuid.uuid4()
    user.email = email
    return user


def _run(repo, user):
    with patch(f"{_MOD}.find_user", return_value=user):
        return AcceptInviteUseCase(repo, _make_uow()).execute(
            AcceptInviteInput(token="tok", account_id=str(uuid.uuid4()))
        )


class TestAcceptInviteUseCase:
    def test_creates_membership_and_marks_accepted(self):
        inv = _invite()
        repo = MagicMock()
        repo.find_by_token_hash.return_value = inv
        repo.find_membership.return_value = None
        user = _user()

        result = _run(repo, user)

        assert result.organization_id == inv.organization_id
        assert result.role == "manager"
        repo.add_membership.assert_called_once_with(inv.organization_id, user.id, "manager")
        assert inv.accepted_at is not None

    def test_raises_not_found_for_unknown_token(self):
        repo = MagicMock()
        repo.find_by_token_hash.return_value = None

        with pytest.raises(ResourceNotFound):
            _run(repo, _user())

    @pytest.mark.parametrize(
        "overrides",
        [
            {"revoked_at": datetime.now(UTC)},
            {"accepted_at": datetime.now(UTC)},
            {"expires_at": datetime.now(UTC) - timedelta(minutes=1)},
        ],
    )
    def test_raises_gone_for_unusable_invite(self, overrides):
        repo = MagicMock()
        repo.find_by_token_hash.return_value = _invite(**overrides)

        with pytest.raises(Gone):
            _run(repo, _user())

    def test_raises_forbidden_when_email_mismatch(self):
        repo = MagicMock()
        repo.find_by_token_hash.return_value = _invite()

        with pytest.raises(Forbidden):
            _run(repo, _user("other@example.com"))

    def test_raises_forbidden_when_user_unknown(self):
        repo = MagicMock()
        repo.find_by_token_hash.return_value = _invite()

        with pytest.raises(Forbidden):
            _run(repo, None)

    def test_raises_conflict_when_already_member(self):
        repo = MagicMock()
        repo.find_by_token_hash.return_value = _invite()
        repo.find_membership.return_value = MagicMock()

        with pytest.raises(Conflict):
            _run(repo, _user())

        repo.add_membership.assert_not_called()
