"""X (Twitter) OAuth 2.0 with PKCE.

Docs: https://docs.x.com/resources/fundamentals/authentication/oauth-2-0/authorization-code
"""
from __future__ import annotations

import base64
import hashlib
import secrets
import urllib.parse

import httpx

from src.application.errors.http.bad_request import BadRequest
from src.infra.gateways.social import config as social_config
from src.infra.gateways.social.config import callback_url
from src.infra.gateways.social.providers.base import ProviderAccount, ProviderTokens

_AUTHORIZE_URL = "https://twitter.com/i/oauth2/authorize"
_TOKEN_URL = "https://api.twitter.com/2/oauth2/token"
_ME_URL = "https://api.twitter.com/2/users/me"

_SCOPES = ["tweet.read", "tweet.write", "users.read", "offline.access"]


def generate_pkce_pair() -> tuple[str, str]:
    verifier = secrets.token_urlsafe(64)[:128]
    digest = hashlib.sha256(verifier.encode("ascii")).digest()
    challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")
    return verifier, challenge


class _TwitterProvider:
    platform = "twitter"

    def build_auth_url(self, state: str, code_challenge: str | None = None, base_url: str | None = None) -> str:
        if not code_challenge:
            raise ValueError("twitter requires PKCE code_challenge")
        params = {
            "response_type": "code",
            "client_id": social_config.get_twitter_client_id(),
            "redirect_uri": callback_url(self.platform, base_url),
            "scope": " ".join(_SCOPES),
            "state": state,
            "code_challenge": code_challenge,
            "code_challenge_method": "S256",
        }
        return f"{_AUTHORIZE_URL}?{urllib.parse.urlencode(params)}"

    async def exchange_code(self, code: str, code_verifier: str | None = None, base_url: str | None = None) -> ProviderTokens:
        if not code_verifier:
            raise BadRequest("missing pkce verifier")
        data = {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": callback_url(self.platform, base_url),
            "client_id": social_config.get_twitter_client_id(),
            "code_verifier": code_verifier,
        }
        auth = (social_config.get_twitter_client_id(), social_config.get_twitter_client_secret()) if social_config.get_twitter_client_secret() else None
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                _TOKEN_URL,
                data=data,
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                auth=auth,
            )
        if resp.status_code != 200:
            raise BadRequest("twitter token exchange failed")
        body = resp.json()
        return ProviderTokens(
            access_token=body["access_token"],
            refresh_token=body.get("refresh_token"),
            expires_in=body.get("expires_in"),
            scopes=_SCOPES,
        )

    async def fetch_account(self, tokens: ProviderTokens) -> tuple[ProviderAccount, ProviderTokens]:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(
                _ME_URL,
                headers={"Authorization": f"Bearer {tokens.access_token}"},
            )
        if resp.status_code != 200:
            raise BadRequest("twitter /users/me failed")
        data = resp.json().get("data", {})
        return (
            ProviderAccount(
                external_id=str(data.get("id", "")),
                username=data.get("username", ""),
            ),
            tokens,
        )


def twitter_provider() -> _TwitterProvider:
    return _TwitterProvider()
