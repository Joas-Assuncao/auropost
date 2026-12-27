"""LinkedIn OAuth 2.0 provider (member posts).

Docs: https://learn.microsoft.com/en-us/linkedin/shared/authentication/authorization-code-flow
"""
from __future__ import annotations

import urllib.parse

import httpx

from src.application.errors.http.bad_request import BadRequest
from src.infra.gateways.social import config as social_config
from src.infra.gateways.social.config import callback_url
from src.infra.gateways.social.providers.base import ProviderAccount, ProviderTokens

_AUTHORIZE_URL = "https://www.linkedin.com/oauth/v2/authorization"
_TOKEN_URL = "https://www.linkedin.com/oauth/v2/accessToken"
_USERINFO_URL = "https://api.linkedin.com/v2/userinfo"

_SCOPES = ["openid", "profile", "w_member_social"]


class _LinkedInProvider:
    platform = "linkedin"

    def build_auth_url(self, state: str, code_challenge: str | None = None, base_url: str | None = None) -> str:
        params = {
            "response_type": "code",
            "client_id": social_config.get_linkedin_client_id(),
            "redirect_uri": callback_url(self.platform, base_url),
            "state": state,
            "scope": " ".join(_SCOPES),
        }
        return f"{_AUTHORIZE_URL}?{urllib.parse.urlencode(params)}"

    async def exchange_code(self, code: str, code_verifier: str | None = None, base_url: str | None = None) -> ProviderTokens:
        data = {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": callback_url(self.platform, base_url),
            "client_id": social_config.get_linkedin_client_id(),
            "client_secret": social_config.get_linkedin_client_secret(),
        }
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                _TOKEN_URL,
                data=data,
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )
        if resp.status_code != 200:
            raise BadRequest("linkedin token exchange failed")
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
                _USERINFO_URL,
                headers={"Authorization": f"Bearer {tokens.access_token}"},
            )
        if resp.status_code != 200:
            raise BadRequest("linkedin userinfo failed")
        info = resp.json()
        return (
            ProviderAccount(
                external_id=info["sub"],
                username=info.get("name") or info.get("email") or info["sub"],
            ),
            tokens,
        )


def linkedin_provider() -> _LinkedInProvider:
    return _LinkedInProvider()
