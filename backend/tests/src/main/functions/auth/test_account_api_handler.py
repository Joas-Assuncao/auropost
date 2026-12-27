"""Integração do entrypoint src/main/functions/auth/account_api.py."""

from __future__ import annotations

import json
from unittest.mock import MagicMock, patch

from sqlalchemy.orm import Session

from src.application.errors.http.unauthorized import Unauthorized
from src.application.usecases.auth.google_callback_usecase import GoogleCallbackResult
from src.kernel.di.registry import Registry

Registry.get_instance().register_factory(Session, MagicMock)

with patch("src.infra.database.session.init_session_factory"):
    from src.main.functions.auth.account_api import handler

_EXECUTE = "src.application.usecases.auth.google_callback_usecase.GoogleCallbackUseCase.execute"


def _event(query: dict | None) -> dict:
    return {
        "requestContext": {"http": {"method": "GET", "path": "/auth/google/callback"}},
        "rawPath": "/auth/google/callback",
        "headers": {},
        "body": None,
        "cookies": [],
        "pathParameters": None,
        "queryStringParameters": query,
    }


class TestGoogleCallbackRoute:
    def test_sets_cookies_and_redirects_with_id_token_fragment(self):
        with patch(_EXECUTE, return_value=GoogleCallbackResult("idt", "rt", origin=None)) as execute:
            result = handler(_event({"code": "abc", "state": "st"}), None)

        assert result["statusCode"] == 307
        assert result["headers"]["Location"] == "http://localhost:5173/auth/callback#id_token=idt"
        names = sorted(c.split("=")[0] for c in result["cookies"])
        assert names == ["id_token", "refresh_token"]
        assert any("SameSite=Lax" in c for c in result["cookies"])
        sent = execute.call_args.args[0]
        assert (sent.code, sent.state) == ("abc", "st")

    def test_uses_origin_when_it_is_an_allowed_frontend(self):
        with patch(_EXECUTE, return_value=GoogleCallbackResult("idt", "rt", origin="http://localhost:5173/")):
            result = handler(_event({"code": "abc"}), None)

        assert result["headers"]["Location"].startswith("http://localhost:5173/auth/callback#")

    def test_missing_code_is_validation_error(self):
        result = handler(_event(None), None)

        assert result["statusCode"] == 400
        assert json.loads(result["body"])["code"] == "VALIDATION"

    def test_invalid_code_returns_401(self):
        with patch(_EXECUTE, side_effect=Unauthorized("Failed to exchange authorization code")):
            result = handler(_event({"code": "bad"}), None)

        assert result["statusCode"] == 401
