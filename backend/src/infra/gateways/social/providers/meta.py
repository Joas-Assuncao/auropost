"""Meta (Facebook) OAuth provider.

Handles Facebook Pages OAuth via Facebook Login. Instagram uses its own
provider (providers/instagram.py) with the Instagram Login API.

Docs:
- https://developers.facebook.com/docs/facebook-login/guides/access-tokens
"""
from __future__ import annotations

import urllib.parse

import httpx

from src.application.errors.http.bad_request import BadRequest
from src.infra.gateways.social import config as social_config
from src.infra.gateways.social.config import (  # noqa: PLC2701
    _GRAPH_BASE,
    _GRAPH_VERSION,
    callback_url,
)
from src.infra.gateways.social.providers.base import ProviderAccount, ProviderTokens

_AUTHORIZE_URL = f"https://www.facebook.com/{_GRAPH_VERSION}/dialog/oauth"
_TOKEN_URL = f"https://graph.facebook.com/{_GRAPH_VERSION}/oauth/access_token"

# Facebook Pages scopes — valid as of Meta API v19.0+
_FACEBOOK_SCOPES = [
    "pages_show_list",
    "pages_manage_posts",
    "pages_read_engagement",
]


class _MetaProvider:
    def __init__(self, platform: str, scopes: list[str]) -> None:
        self.platform = platform
        self.scopes = scopes

    def build_auth_url(self, state: str, code_challenge: str | None = None, base_url: str | None = None) -> str:
        params = {
            "client_id": social_config.get_meta_client_id(),
            "redirect_uri": callback_url(self.platform, base_url),
            "response_type": "code",
            "state": state,
            "scope": ",".join(self.scopes),
        }
        return f"{_AUTHORIZE_URL}?{urllib.parse.urlencode(params)}"

    async def exchange_code(self, code: str, code_verifier: str | None = None, base_url: str | None = None) -> ProviderTokens:
        params = {
            "client_id": social_config.get_meta_client_id(),
            "client_secret": social_config.get_meta_client_secret(),
            "redirect_uri": callback_url(self.platform, base_url),
            "code": code,
        }
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(_TOKEN_URL, params=params)
        if resp.status_code != 200:
            raise BadRequest("meta token exchange failed")
        data = resp.json()
        return ProviderTokens(
            access_token=data["access_token"],
            expires_in=data.get("expires_in"),
            scopes=self.scopes,
        )

    async def fetch_account(self, tokens: ProviderTokens) -> tuple[ProviderAccount, ProviderTokens]:
        async with httpx.AsyncClient(timeout=15.0) as client:
            pages_resp = await client.get(
                f"{_GRAPH_BASE}/me/accounts",
                params={"access_token": tokens.access_token, "fields": "id,name,access_token"},
            )
        if pages_resp.status_code != 200:
            raise BadRequest("meta /me/accounts failed")
        pages = pages_resp.json().get("data", [])
        if not pages:
            raise BadRequest("No Facebook Pages were authorized. Connect a Page to continue.",
            )
        page = pages[0]
        return (
            ProviderAccount(external_id=page["id"], username=page["name"]),
            ProviderTokens(
                access_token=page["access_token"],
                expires_in=None,
                scopes=tokens.scopes,
            ),
        )


def facebook_provider() -> _MetaProvider:
    return _MetaProvider("facebook", _FACEBOOK_SCOPES)
