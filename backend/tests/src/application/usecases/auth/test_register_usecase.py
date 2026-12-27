"""
Testes unitários para RegisterUseCase.
"""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from src.application.usecases.auth.register_usecase import (
    RegisterInput,
    RegisterUseCase,
)
from src.infra.gateways.auth_gateway import LoginResult, RegisterResult


class TestRegisterUseCase:
    def _make_usecase(
        self,
        mock_auth: MagicMock,
        mock_user_repo: MagicMock,
        mock_org_repo: MagicMock,
        mock_uow: MagicMock,
    ) -> RegisterUseCase:
        usecase = object.__new__(RegisterUseCase)
        usecase.auth_gateway = mock_auth
        usecase.user_repository = mock_user_repo
        usecase.organization_repository = mock_org_repo
        usecase.uow = mock_uow
        return usecase

    def test_creates_user_and_returns_tokens(self):
        mock_auth = MagicMock()
        mock_auth.register.return_value = RegisterResult(cognito_sub="sub-abc")
        mock_auth.login.return_value = LoginResult(
            id_token="id-token",
            refresh_token="refresh-token",
            sub="sub-abc",
            email="new@example.com",
        )

        mock_user_repo = MagicMock()
        mock_org_repo = MagicMock()

        # Simula context manager do UoW
        mock_session = MagicMock()
        mock_uow = MagicMock()
        mock_uow.__enter__ = MagicMock(return_value=mock_session)
        mock_uow.__exit__ = MagicMock(return_value=False)

        usecase = self._make_usecase(mock_auth, mock_user_repo, mock_org_repo, mock_uow)

        result = usecase.execute(
            RegisterInput(email="new@example.com", password="Pass123!", name="João")
        )

        mock_auth.register.assert_called_once_with(email="new@example.com", password="Pass123!")
        mock_user_repo.save.assert_called_once()
        saved_user = mock_user_repo.save.call_args[0][0]
        assert not hasattr(saved_user, "password_hash")
        mock_auth.login.assert_called_once_with(email="new@example.com", password="Pass123!")
        assert result.id_token == "id-token"
        assert result.sub == "sub-abc"

    def test_propagates_cognito_error_on_duplicate_email(self):
        from botocore.exceptions import ClientError

        mock_auth = MagicMock()
        mock_auth.register.side_effect = ClientError(
            {"Error": {"Code": "UsernameExistsException", "Message": "User already exists"}},
            "SignUp",
        )

        usecase = self._make_usecase(
            mock_auth, MagicMock(), MagicMock(), MagicMock()
        )

        with pytest.raises(ClientError):
            usecase.execute(
                RegisterInput(email="dup@example.com", password="Pass123!", name="Dup")
            )
