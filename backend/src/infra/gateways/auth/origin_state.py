"""JWT assinado que carrega a origem do frontend através do round-trip OAuth.

Permite devolver o usuário ao mesmo frontend de onde partiu quando vários
frontends compartilham um único backend.
"""

from __future__ import annotations

import time

from jose import JWTError, jwt

from src.infra.gateways.secrets.ssm import SecretGroup, get_secret

_TTL_SECONDS = 600


class OriginStateError(ValueError):
    pass


def _secret() -> str:
    value = get_secret(SecretGroup.CRYPTO, "oauth-state-secret")
    if not value:
        raise OriginStateError("OAUTH_STATE_SECRET is not configured")
    return value


def sign_origin(origin: str) -> str:
    now = int(time.time())
    return jwt.encode({"o": origin, "iat": now, "exp": now + _TTL_SECONDS}, _secret(), algorithm="HS256")


def verify_origin(token: str) -> str | None:
    try:
        decoded = jwt.decode(token, _secret(), algorithms=["HS256"])
    except JWTError:
        return None
    return decoded.get("o")


def pick_frontend_url(origin: str | None, frontend_urls: list[str]) -> str:
    if origin:
        normalized = origin.rstrip("/")
        if normalized in frontend_urls:
            return normalized
    return frontend_urls[0]
