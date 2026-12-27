"""
Testes unitários para LoginUseCase.

Padrão AAA. Mock do AuthGateway — testa comportamento, não implementação.
"""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from src.application.usecases.auth.login_usecase import LoginInput, LoginUseCase
from src.infra.gateways.auth_gateway import LoginResult


class TestLoginUseCase:
    def _make_usecase(self, mock_gateway: MagicMock) -> LoginUseCase:
        usecase = object.__new__(LoginUseCase)
        usecase.auth_gateway = mock_gateway
        return usecase

    def test_returns_login_result_on_valid_credentials(self):
        mock_gateway = MagicMock()
        mock_gateway.login.return_value = LoginResult(
            id_token="id-token-value",
            refresh_token="refresh-token-value",
            sub="cognito-sub-123",
            email="user@example.com",
        )
        usecase = self._make_usecase(mock_gateway)

        result = usecase.execute(LoginInput(email="user@example.com", password="Pass123!"))

        assert result.id_token == "id-token-value"
        assert result.refresh_token == "refresh-token-value"
        assert result.sub == "cognito-sub-123"
        assert result.email == "user@example.com"
        mock_gateway.login.assert_called_once_with(email="user@example.com", password="Pass123!")

    def test_propagates_client_error_from_gateway(self):
        from botocore.exceptions import ClientError

        mock_gateway = MagicMock()
        mock_gateway.login.side_effect = ClientError(
            {"Error": {"Code": "NotAuthorizedException", "Message": "Incorrect credentials"}},
            "AdminInitiateAuth",
        )
        usecase = self._make_usecase(mock_gateway)

        with pytest.raises(ClientError):
            usecase.execute(LoginInput(email="user@example.com", password="wrong"))
