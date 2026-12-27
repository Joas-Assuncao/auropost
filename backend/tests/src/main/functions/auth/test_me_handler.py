"""
Testes de integração para src/main/functions/auth/me.py.
"""

from __future__ import annotations

import json
from unittest.mock import MagicMock, patch

from sqlalchemy.orm import Session

# Registra Session mock antes do handler ser importado (evita init_session_factory real)
from src.kernel.di.registry import Registry

Registry.get_instance().register_factory(Session, MagicMock)

from src.main.functions.auth.me import handler  # noqa: E402


def _make_event(account_id: str | None = None) -> dict:
    claims = {}
    if account_id:
        claims["custom:db_user_id"] = account_id

    return {
        "body": None,
        "pathParameters": None,
        "queryStringParameters": None,
        "requestContext": {
            "authorizer": {
                "jwt": {"claims": claims}
            }
        },
        "cookies": [],
    }


class TestMeHandler:
    def test_returns_200_with_user_data_when_authenticated(self):
        from src.application.entities.user import User

        mock_user = User(
            id="uid-1",
            email="me@test.com",
            name="Me",
            cognito_sub="sub-1",
        )

        with patch(
            "src.infra.database.repositories.user_repository.UserRepository.find_by_id",
            return_value=mock_user,
        ):
            result = handler(_make_event(account_id="uid-1"), None)

        assert result["statusCode"] == 200
        body = json.loads(result["body"])
        assert body["email"] == "me@test.com"
        assert body["id"] == "uid-1"

    def test_returns_401_when_no_account_id(self):
        result = handler(_make_event(account_id=None), None)

        assert result["statusCode"] == 401
