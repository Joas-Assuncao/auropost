"""
cookies.py — helper para setar cookies httpOnly na resposta Lambda.

API Gateway v2 (HTTP API) aceita `cookies` como lista de strings no response,
cada item no formato Set-Cookie completo.

Paths e Max-Age espelham o legado (shared/auth/cookies.py) para coexistência
durante a migração — id_token em Path=/, refresh_token em Path=/auth.
"""

from __future__ import annotations

ID_TOKEN_MAX_AGE = 60 * 60  # 1h
REFRESH_TOKEN_MAX_AGE = 60 * 60 * 24 * 30  # 30d

ID_TOKEN_COOKIE = "id_token"
REFRESH_TOKEN_COOKIE = "refresh_token"


def samesite_for(secure: bool) -> str:
    # Browsers rejeitam SameSite=None sem Secure: em dev (HTTP) cai para Lax.
    return "None" if secure else "Lax"


def _format_cookie(
    name: str,
    value: str,
    path: str,
    max_age: int,
    secure: bool,
    samesite: str,
) -> str:
    flags = f"HttpOnly; Path={path}; Max-Age={max_age}; SameSite={samesite}"
    if secure:
        flags += "; Secure"
    return f"{name}={value}; {flags}"


def build_auth_cookies(
    id_token: str,
    refresh_token: str,
    secure: bool = True,
    samesite: str = "None",
) -> list[str]:
    return [
        _format_cookie("id_token", id_token, "/", ID_TOKEN_MAX_AGE, secure, samesite),
        _format_cookie("refresh_token", refresh_token, "/auth", REFRESH_TOKEN_MAX_AGE, secure, samesite),
    ]


def clear_auth_cookies(secure: bool = True, samesite: str = "None") -> list[str]:
    return [
        _format_cookie("id_token", "", "/", 0, secure, samesite),
        _format_cookie("refresh_token", "", "/auth", 0, secure, samesite),
    ]
