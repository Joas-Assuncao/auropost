"""Integração do entrypoint src/main/functions/auth/public_api.py (sem DB)."""

from __future__ import annotations

import json
from unittest.mock import patch

from src.infra.gateways.auth_gateway import RefreshResult
from src.main.functions.auth.public_api import handler


def _event(method: str, path: str, query: dict | None = None, cookies: list[str] | None = None, headers=None) -> dict:
    return {
        "requestContext": {"http": {"method": method, "path": path}},
        "rawPath": path,
        "headers": headers or {},
        "body": None,
        "cookies": cookies or [],
        "pathParameters": None,
        "queryStringParameters": query,
    }


class TestPublicAuthApi:
    def test_google_redirects_to_hosted_ui(self):
        result = handler(_event("GET", "/auth/google"), None)

        assert result["statusCode"] == 307
        location = result["headers"]["Location"]
        assert location.startswith("https://")
        assert "/oauth2/authorize?" in location
        assert "identity_provider=Google" in location
        assert "client_id=test-client-id" in location
        assert result["body"] == ""

    def test_google_signs_origin_when_provided(self):
        with patch("src.application.usecases.auth.google_auth_url_usecase.sign_origin", return_value="st"):
            result = handler(_event("GET", "/auth/google", {"origin": "http://localhost:5173"}), None)

        assert "state=st" in result["headers"]["Location"]

    def test_logout_clears_both_cookies(self):
        result = handler(_event("POST", "/auth/logout"), None)

        assert result["statusCode"] == 200
        assert json.loads(result["body"]) == {"message": "Logged out successfully"}
        assert sorted(c.split("=")[0] for c in result["cookies"]) == ["id_token", "refresh_token"]
        assert all("Max-Age=0" in c for c in result["cookies"])

    def test_refresh_requires_refresh_cookie(self):
        result = handler(_event("POST", "/auth/refresh"), None)

        assert result["statusCode"] == 401

    def test_refresh_requires_expired_id_token(self):
        result = handler(_event("POST", "/auth/refresh", cookies=["refresh_token=rt"]), None)

        assert result["statusCode"] == 401
        assert "id token" in json.loads(result["body"])["message"]

    def test_refresh_returns_new_token_and_cookies(self):
        with patch(
            "src.application.usecases.auth.refresh_session_usecase.RefreshSessionUseCase.execute",
            return_value=RefreshResult(id_token="new", expires_in=3600, refresh_token="rt"),
        ) as execute:
            result = handler(
                _event("POST", "/auth/refresh", cookies=["refresh_token=rt"], headers={"authorization": "Bearer old"}),
                None,
            )

        assert result["statusCode"] == 200
        assert json.loads(result["body"]) == {"id_token": "new", "expires_in": 3600}
        assert any(c.startswith("id_token=new;") for c in result["cookies"])
        sent = execute.call_args.args[0]
        assert (sent.refresh_token, sent.expired_id_token) == ("rt", "old")

    def test_refresh_falls_back_to_id_token_cookie(self):
        with patch(
            "src.application.usecases.auth.refresh_session_usecase.RefreshSessionUseCase.execute",
            return_value=RefreshResult(id_token="new", expires_in=3600, refresh_token="rt"),
        ) as execute:
            handler(_event("POST", "/auth/refresh", cookies=["refresh_token=rt", "id_token=old-cookie"]), None)

        assert execute.call_args.args[0].expired_id_token == "old-cookie"
