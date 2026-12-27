"""Common contract for social OAuth providers."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol


@dataclass
class ProviderTokens:
    access_token: str
    refresh_token: str | None = None
    expires_in: int | None = None
    scopes: list[str] = field(default_factory=list)


@dataclass
class ProviderAccount:
    external_id: str
    username: str


class Provider(Protocol):
    platform: str

    def build_auth_url(self, state: str, code_challenge: str | None = None, base_url: str | None = None) -> str: ...

    async def exchange_code(self, code: str, code_verifier: str | None = None, base_url: str | None = None) -> ProviderTokens: ...

    async def fetch_account(self, tokens: ProviderTokens) -> tuple[ProviderAccount, ProviderTokens]:
        """Resolve the account info (username + external id) from the tokens.
        Some providers may swap the access token for a longer-lived/scoped one
        here (e.g. Facebook user→page token), in which case the returned
        ``ProviderTokens`` reflects the final token to persist.
        """
        ...
