"""Instagram OAuth provider using the Instagram Login API (graph.instagram.com).

This provider uses the direct Instagram OAuth flow — NOT Facebook Login.
The authorize endpoint is api.instagram.com/oauth/authorize, which is the only
endpoint that accepts instagram_business_* scopes introduced in 2025.

Docs:
- https://developers.facebook.com/docs/instagram-platform/instagram-api-with-instagram-login
- https://developers.facebook.com/docs/instagram-platform/reference/ig-user
"""
from __future__ import annotations

import logging
import urllib.parse

import httpx

from src.application.errors.http.bad_request import BadRequest
from src.infra.gateways.social import config as social_config
from src.infra.gateways.social.config import INSTAGRAM_GRAPH_BASE, callback_url
from src.infra.gateways.social.providers.base import ProviderAccount, ProviderTokens

_logger = logging.getLogger(__name__)

_AUTHORIZE_URL = "https://www.instagram.com/oauth/authorize"
_SHORT_TOKEN_URL = "https://api.instagram.com/oauth/access_token"
# Unversioned on purpose: graph.instagram.com/access_token does not accept a
# version segment in the path (returns IGApiException code 100 "method type: get" if present).
_LONG_TOKEN_URL = "https://graph.instagram.com/access_token"

_BASE_SCOPES = [
    "instagram_business_basic",
    "instagram_business_content_publish",
]
_INSIGHTS_SCOPE = "instagram_business_manage_insights"


def _build_scopes() -> list[str]:
    if social_config.instagram_insights_scope_enabled():
        return [*_BASE_SCOPES, _INSIGHTS_SCOPE]
    return list(_BASE_SCOPES)


class _InstagramProvider:
    platform = "instagram"

    def __init__(self) -> None:
        self.scopes = _build_scopes()

    def build_auth_url(self, state: str, code_challenge: str | None = None, base_url: str | None = None) -> str:
        client_id = social_config.get_instagram_client_id()
        redirect_uri = callback_url(self.platform, base_url)
        params = {
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "state": state,
            "scope": ",".join(self.scopes),
        }
        return f"{_AUTHORIZE_URL}?{urllib.parse.urlencode(params)}"

    async def exchange_code(self, code: str, code_verifier: str | None = None, base_url: str | None = None) -> ProviderTokens:
        short_token = await self._exchange_short_token(code, base_url)
        return await self._exchange_long_token(short_token)

    async def _exchange_short_token(self, code: str, base_url: str | None) -> str:
        client_id = social_config.get_instagram_client_id()
        client_secret = social_config.get_instagram_client_secret()
        redirect_uri = callback_url(self.platform, base_url)
        data = {
            "client_id": client_id,
            "client_secret": client_secret,
            "grant_type": "authorization_code",
            "redirect_uri": redirect_uri,
            "code": code,
        }
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(_SHORT_TOKEN_URL, data=data)
        if resp.status_code != 200:
            _logger.error("[instagram] short-lived token exchange failed: %s", resp.text)
            raise BadRequest("instagram short-lived token exchange failed")
        return resp.json()["access_token"]

    async def _exchange_long_token(self, short_token: str) -> ProviderTokens:
        client_secret = social_config.get_instagram_client_secret()
        params = {
            "grant_type": "ig_exchange_token",
            "client_secret": client_secret,
            "access_token": short_token,
        }
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(_LONG_TOKEN_URL, params=params)
        if resp.status_code != 200:
            _logger.error("[instagram] long-lived token exchange failed: %s", resp.text)
            raise BadRequest("instagram long-lived token exchange failed")
        data = resp.json()
        return ProviderTokens(
            access_token=data["access_token"],
            expires_in=data.get("expires_in"),
            scopes=self.scopes,
        )

    async def fetch_account(self, tokens: ProviderTokens) -> tuple[ProviderAccount, ProviderTokens]:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(
                f"{INSTAGRAM_GRAPH_BASE}/me",
                params={"fields": "id,username,name,account_type", "access_token": tokens.access_token},
            )
        if resp.status_code != 200:
            raise BadRequest("instagram /me fetch failed")
        data = resp.json()
        return (
            ProviderAccount(external_id=data["id"], username=data.get("username", "")),
            tokens,
        )


def instagram_provider() -> _InstagramProvider:
    return _InstagramProvider()
