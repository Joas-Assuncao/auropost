from __future__ import annotations

import json
import uuid
from unittest.mock import MagicMock, patch

from src.application.usecases.social.list_accounts_usecase import (
    ListSocialAccountsInput,
    ListSocialAccountsUseCase,
)


def _make_account(platform: str, scopes: list[str] | None) -> MagicMock:
    account = MagicMock()
    account.platform = platform
    account.username = "brand"
    account.external_id = "ext-1"
    account.connected_at = None
    account.token_expires_at = None
    account.scopes = json.dumps(scopes) if scopes is not None else None
    return account


def _make_uow(session: MagicMock) -> MagicMock:
    uow = MagicMock()
    uow.__enter__ = MagicMock(return_value=session)
    uow.__exit__ = MagicMock(return_value=False)
    return uow


class TestListSocialAccountsUseCase:
    @patch("src.application.usecases.social.list_accounts_usecase.assert_workspace_access")
    @patch("src.application.usecases.social.list_accounts_usecase.require_user_id")
    def test_instagram_with_insights_scope_has_insights_capability(self, mock_require_user_id, mock_assert_access, monkeypatch):
        monkeypatch.setenv("STAGE", "dev")
        mock_require_user_id.return_value = uuid.uuid4()
        repo = MagicMock()
        repo.list_active.return_value = [
            _make_account("instagram", ["instagram_business_basic", "instagram_business_manage_insights"])
        ]
        session = MagicMock()
        usecase = ListSocialAccountsUseCase(social_account_repository=repo, uow=_make_uow(session))

        rows = usecase.execute(ListSocialAccountsInput(workspace_id=str(uuid.uuid4()), account_id="acc-1"))

        assert rows[0]["capabilities"] == {"publish": True, "insights": True}
        assert rows[0]["reconnect_required"] is False

    @patch("src.application.usecases.social.list_accounts_usecase.assert_workspace_access")
    @patch("src.application.usecases.social.list_accounts_usecase.require_user_id")
    def test_instagram_without_insights_scope_requires_reconnect(self, mock_require_user_id, mock_assert_access, monkeypatch):
        monkeypatch.setenv("STAGE", "dev")
        mock_require_user_id.return_value = uuid.uuid4()
        repo = MagicMock()
        repo.list_active.return_value = [
            _make_account("instagram", ["instagram_business_basic"])
        ]
        session = MagicMock()
        usecase = ListSocialAccountsUseCase(social_account_repository=repo, uow=_make_uow(session))

        rows = usecase.execute(ListSocialAccountsInput(workspace_id=str(uuid.uuid4()), account_id="acc-1"))

        assert rows[0]["capabilities"] == {"publish": True, "insights": False}
        assert rows[0]["reconnect_required"] is True

    @patch("src.application.usecases.social.list_accounts_usecase.assert_workspace_access")
    @patch("src.application.usecases.social.list_accounts_usecase.require_user_id")
    def test_instagram_outside_dev_never_requires_reconnect(self, mock_require_user_id, mock_assert_access, monkeypatch):
        monkeypatch.setenv("STAGE", "prod")
        mock_require_user_id.return_value = uuid.uuid4()
        repo = MagicMock()
        repo.list_active.return_value = [
            _make_account("instagram", ["instagram_business_basic"])
        ]
        session = MagicMock()
        usecase = ListSocialAccountsUseCase(social_account_repository=repo, uow=_make_uow(session))

        rows = usecase.execute(ListSocialAccountsInput(workspace_id=str(uuid.uuid4()), account_id="acc-1"))

        assert rows[0]["capabilities"] == {"publish": True, "insights": False}
        assert rows[0]["reconnect_required"] is False

    @patch("src.application.usecases.social.list_accounts_usecase.assert_workspace_access")
    @patch("src.application.usecases.social.list_accounts_usecase.require_user_id")
    def test_linkedin_has_no_insights_provider_and_never_requires_reconnect(self, mock_require_user_id, mock_assert_access):
        mock_require_user_id.return_value = uuid.uuid4()
        repo = MagicMock()
        repo.list_active.return_value = [_make_account("linkedin", ["w_member_social"])]
        session = MagicMock()
        usecase = ListSocialAccountsUseCase(social_account_repository=repo, uow=_make_uow(session))

        rows = usecase.execute(ListSocialAccountsInput(workspace_id=str(uuid.uuid4()), account_id="acc-1"))

        assert rows[0]["capabilities"] == {"publish": True, "insights": False}
        assert rows[0]["reconnect_required"] is False
