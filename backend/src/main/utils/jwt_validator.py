"""
jwt_validator — valida id_token Cognito manualmente via JWKS.

O API Gateway httpApi do projeto não tem JWT authorizer configurado, então
o adapter precisa validar o token igual ao legado (shared/auth/cognito.py).

Cache do JWKS é módulo-level: sobrevive ao container reuse, refetched no cold start.
Usa urllib.request da stdlib para evitar adicionar httpx ao layer.
"""

from __future__ import annotations

import json
import urllib.request
from typing import Any

from jose import JWTError
from jose import jwt as jose_jwt

from src.application.errors.http.unauthorized import Unauthorized

_jwks_cache: dict[str, Any] | None = None


def _get_jwks(jwks_url: str) -> dict[str, Any]:
    global _jwks_cache
    if _jwks_cache is None:
        with urllib.request.urlopen(jwks_url, timeout=5.0) as response:  # noqa: S310
            _jwks_cache = json.loads(response.read().decode("utf-8"))
    return _jwks_cache  # type: ignore[return-value]


def _find_signing_key(jwks: dict[str, Any], kid: str) -> dict[str, Any]:
    for key in jwks.get("keys", []):
        if key.get("kid") == kid:
            return key
    raise Unauthorized("Token signing key not found")


def validate_id_token(
    token: str,
    audience: str,
    issuer: str,
    jwks_url: str,
) -> dict[str, Any]:
    """
    Valida o id_token Cognito e retorna os claims.
    Lança Unauthorized em qualquer falha.
    """
    if not token:
        raise Unauthorized("Not authenticated")

    try:
        header = jose_jwt.get_unverified_header(token)
    except JWTError as exc:
        raise Unauthorized("Invalid token format") from exc

    kid = header.get("kid")
    if not kid:
        raise Unauthorized("Token missing kid")

    jwks = _get_jwks(jwks_url)
    signing_key = _find_signing_key(jwks, kid)

    try:
        payload = jose_jwt.decode(
            token,
            signing_key,
            algorithms=["RS256"],
            audience=audience,
            issuer=issuer,
            options={"verify_at_hash": False},
        )
    except JWTError as exc:
        raise Unauthorized("Invalid or expired token") from exc

    if not payload.get("sub"):
        raise Unauthorized("Invalid token claims")

    return payload
