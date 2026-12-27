from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from unittest.mock import MagicMock, patch

import pytest

from src.application.errors.application.conflict import Conflict
from src.application.errors.application.forbidden import Forbidden
from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.usecases.organization.list_invites_usecase import (
    ListInvitesInput,
    ListInvitesUseCase,
)
from src.application.usecases.organization.preview_invite_usecase import (
    PreviewInviteInput,
    PreviewInviteUseCase,
)
from src.application.usecases.organization.revoke_invite_usecase import (
    RevokeInviteInput,
    RevokeInviteUseCase,
)


def _make_uow():
    uow = MagicMock()
    uow.__enter__ = MagicMock(return_value=MagicMock())
    uow.__exit__ = MagicMock(return_value=False)
    return uow


def _invite(**overrides):
    inv = MagicMock()
    inv.id = uuid.uuid4()
    inv.email = "x@y.com"
    inv.role = "manager"
    inv.expires_at = datetime.now(UTC) + timedelta(days=3)
    inv.created_at = datetime.now(UTC)
    inv.revoked_at = None
    inv.accepted_at = None
    inv.organization_id = uuid.uuid4()
    for k, v in overrides.items():
        setattr(inv, k, v)
    return inv


class TestListInvitesUseCase:
    def test_returns_serialized_pending_invites(self):
        org_id = uuid.uuid4()
        inv = _invite()
        repo = MagicMock()
        repo.list_pending.return_value = [inv]

        with patch(
            "src.application.usecases.organization.list_invites_usecase.get_user_org_ids",
            return_value=[org_id],
        ):
            result = ListInvitesUseCase(repo, _make_uow()).execute(
                ListInvitesInput(org_id=str(org_id), account_id=str(uuid.uuid4()))
            )

        assert result == [
            {
                "id": str(inv.id),
                "email": "x@y.com",
                "role": "manager",
                "expires_at": inv.expires_at.isoformat(),
                "created_at": inv.created_at.isoformat(),
            }
        ]

    def test_raises_forbidden_when_not_member(self):
        with patch(
            "src.application.usecases.organization.list_invites_usecase.get_user_org_ids",
            return_value=[],
        ), pytest.raises(Forbidden):
            ListInvitesUseCase(MagicMock(), _make_uow()).execute(
                ListInvitesInput(org_id=str(uuid.uuid4()), account_id=str(uuid.uuid4()))
            )


class TestRevokeInviteUseCase:
    _MOD = "src.application.usecases.organization.revoke_invite_usecase"

    def _run(self, repo, org_id):
        return RevokeInviteUseCase(repo, _make_uow()).execute(
            RevokeInviteInput(org_id=str(org_id), invite_id=str(uuid.uuid4()), account_id=str(uuid.uuid4()))
        )

    def test_sets_revoked_at(self):
        org_id = uuid.uuid4()
        inv = _invite()
        repo = MagicMock()
        repo.find_by_id_in_org.return_value = inv

        with patch(f"{self._MOD}.get_user_org_ids", return_value=[org_id]):
            self._run(repo, org_id)

        assert inv.revoked_at is not None

    def test_raises_not_found_when_invite_missing(self):
        org_id = uuid.uuid4()
        repo = MagicMock()
        repo.find_by_id_in_org.return_value = None

        with patch(f"{self._MOD}.get_user_org_ids", return_value=[org_id]), pytest.raises(ResourceNotFound):
            self._run(repo, org_id)

    def test_raises_conflict_when_already_revoked(self):
        org_id = uuid.uuid4()
        repo = MagicMock()
        repo.find_by_id_in_org.return_value = _invite(revoked_at=datetime.now(UTC))

        with patch(f"{self._MOD}.get_user_org_ids", return_value=[org_id]), pytest.raises(Conflict):
            self._run(repo, org_id)

    def test_raises_forbidden_when_not_member(self):
        with patch(f"{self._MOD}.get_user_org_ids", return_value=[]), pytest.raises(Forbidden):
            self._run(MagicMock(), uuid.uuid4())


class TestPreviewInviteUseCase:
    @pytest.mark.parametrize(
        ("overrides", "expected"),
        [
            ({}, "pending"),
            ({"revoked_at": datetime.now(UTC)}, "revoked"),
            ({"accepted_at": datetime.now(UTC)}, "accepted"),
            ({"expires_at": datetime.now(UTC) - timedelta(days=1)}, "expired"),
        ],
    )
    def test_reports_status(self, overrides, expected):
        inv = _invite(**overrides)
        repo = MagicMock()
        repo.find_by_token_hash.return_value = inv
        org = MagicMock()
        org.name = "Acme"
        repo.find_organization.return_value = org

        result = PreviewInviteUseCase(repo, _make_uow()).execute(PreviewInviteInput(token="tok"))

        assert result["status"] == expected
        assert result["organization_name"] == "Acme"
        assert result["email"] == "x@y.com"

    def test_raises_not_found_for_unknown_token(self):
        repo = MagicMock()
        repo.find_by_token_hash.return_value = None

        with pytest.raises(ResourceNotFound):
            PreviewInviteUseCase(repo, _make_uow()).execute(PreviewInviteInput(token="nope"))
