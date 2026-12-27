"""
Testes de integração para src/main/functions/auth/login.py.

Importam o handler uma vez (cold start simulado) e patcham métodos
na instância já injetada — não recriam o Registry entre testes.
"""

from __future__ import annotations

import json
from unittest.mock import patch

# Garante que a sessão não seja inicializada de verdade no import do módulo
with patch("src.infra.database.session.init_session_factory"):
    from src.main.functions.auth.login import handler


def _make_event(body: dict | None = None) -> dict:
    return {
        "body": json.dumps(body) if body else None,
        "pathParameters": None,
        "queryStringParameters": None,
        "requestContext": {},
        "cookies": [],
    }


class TestLoginHandler:
    def test_returns_200_and_cookies_on_valid_credentials(self):
        from src.infra.gateways.auth_gateway import LoginResult

        mock_result = LoginResult(
            id_token="id-tok",
            refresh_token="ref-tok",
            sub="sub-1",
            email="a@b.com",
        )

        with patch(
            "src.infra.gateways.auth_gateway.AuthGateway.login",
            return_value=mock_result,
        ):
            result = handler(_make_event({"email": "a@b.com", "password": "Pass123!"}), None)

        assert result["statusCode"] == 200
        body = json.loads(result["body"])
        assert body["sub"] == "sub-1"
        assert "id_token" in body
        assert "cookies" in result

    def test_returns_400_when_body_missing_required_fields(self):
        result = handler(_make_event({"email": "a@b.com"}), None)  # sem password

        assert result["statusCode"] == 400
        body = json.loads(result["body"])
        assert body["code"] == "VALIDATION"

    def test_returns_401_on_invalid_credentials(self):
        from botocore.exceptions import ClientError

        with patch(
            "src.infra.gateways.auth_gateway.AuthGateway.login",
            side_effect=ClientError(
                {"Error": {"Code": "NotAuthorizedException", "Message": "Bad creds"}},
                "AdminInitiateAuth",
            ),
        ):
            result = handler(_make_event({"email": "a@b.com", "password": "bad"}), None)

        assert result["statusCode"] == 401
