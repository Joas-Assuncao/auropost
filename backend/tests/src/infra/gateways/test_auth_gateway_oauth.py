from __future__ import annotations

from unittest.mock import MagicMock, patch

import httpx
import pytest
from botocore.exceptions import ClientError
from jose import jwt

from src.application.errors.http.unauthorized import Unauthorized
from src.infra.gateways.auth_gateway import AuthGateway


def _config(secret: str = ""):
    config = MagicMock()
    config.app.aws_region = "sa-east-1"
    config.auth.cognito.client.id = "cid"
    config.auth.cognito.client.secret = secret
    config.auth.cognito.pool.id = "pool"
    config.auth.cognito.domain = "auth.test"
    return config


def _gateway(secret: str = "") -> tuple[AuthGateway, MagicMock]:
    client = MagicMock()
    with patch("src.infra.gateways.auth_gateway.get_cognito_client", return_value=client):
        gateway = AuthGateway(_config(secret))
    return gateway, client


def _expired_token(sub: str = "sub-1") -> str:
    return jwt.encode({"sub": sub}, "k", algorithm="HS256")


class TestAuthGatewayRefresh:
    def test_returns_new_id_token_and_keeps_refresh_token(self):
        gateway, client = _gateway()
        client.admin_initiate_auth.return_value = {"AuthenticationResult": {"IdToken": "new", "ExpiresIn": 1800}}

        result = gateway.refresh("rt", _expired_token())

        assert (result.id_token, result.expires_in, result.refresh_token) == ("new", 1800, "rt")
        kwargs = client.admin_initiate_auth.call_args.kwargs
        assert kwargs["AuthFlow"] == "REFRESH_TOKEN_AUTH"
        assert kwargs["AuthParameters"] == {"REFRESH_TOKEN": "rt"}

    def test_includes_secret_hash_when_client_secret_set(self):
        gateway, client = _gateway(secret="s3cret")
        client.admin_initiate_auth.return_value = {"AuthenticationResult": {}}

        gateway.refresh("rt", _expired_token("sub-9"))

        params = client.admin_initiate_auth.call_args.kwargs["AuthParameters"]
        assert params["SECRET_HASH"] == gateway._secret_hash("sub-9")

    def test_invalid_expired_token_raises_unauthorized(self):
        gateway, client = _gateway()

        with pytest.raises(Unauthorized):
            gateway.refresh("rt", "not-a-jwt")

        client.admin_initiate_auth.assert_not_called()

    def test_cognito_client_error_propagates_for_adapter_mapping(self):
        gateway, client = _gateway()
        client.admin_initiate_auth.side_effect = ClientError(
            {"Error": {"Code": "NotAuthorizedException", "Message": "x"}}, "AdminInitiateAuth"
        )

        with pytest.raises(ClientError):
            gateway.refresh("rt", _expired_token())


class TestAuthGatewayExchangeCode:
    def _http_client(self, handler):
        transport = httpx.MockTransport(handler)
        real_client = httpx.Client
        return lambda: real_client(transport=transport)

    def test_posts_code_and_returns_tokens(self):
        gateway, _client = _gateway(secret="s3cret")
        seen = {}

        def handler(request: httpx.Request) -> httpx.Response:
            seen["url"] = str(request.url)
            seen["body"] = request.content.decode()
            seen["auth"] = request.headers.get("authorization")
            return httpx.Response(200, json={"id_token": "idt", "refresh_token": "rt"})

        with patch("src.infra.gateways.auth_gateway.httpx.Client", self._http_client(handler)):
            tokens = gateway.exchange_code_for_tokens("abc", "https://api.test/auth/google/callback")

        assert (tokens.id_token, tokens.refresh_token) == ("idt", "rt")
        assert seen["url"] == "https://auth.test/oauth2/token"
        assert "grant_type=authorization_code" in seen["body"]
        assert "code=abc" in seen["body"]
        assert "redirect_uri=https%3A%2F%2Fapi.test%2Fauth%2Fgoogle%2Fcallback" in seen["body"]
        assert seen["auth"].startswith("Basic ")

    def test_http_error_raises_unauthorized(self):
        gateway, _client = _gateway()

        def handler(request: httpx.Request) -> httpx.Response:
            return httpx.Response(400, json={"error": "invalid_grant"})

        with patch("src.infra.gateways.auth_gateway.httpx.Client", self._http_client(handler)), \
                pytest.raises(Unauthorized):
            gateway.exchange_code_for_tokens("bad", "https://api.test/cb")


class TestUnverifiedClaims:
    def test_returns_claims_or_none(self):
        assert AuthGateway.unverified_claims(_expired_token("s"))["sub"] == "s"
        assert AuthGateway.unverified_claims("garbage") is None
