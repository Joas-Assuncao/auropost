"""Symmetric encryption for sensitive tokens (OAuth access/refresh tokens).

Uses Fernet (AES128-CBC + HMAC-SHA256) with a key loaded from the
``TOKEN_ENCRYPTION_KEY`` environment variable. Generate one with::

    python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
"""
from __future__ import annotations

from functools import lru_cache

from cryptography.fernet import Fernet, InvalidToken

from src.infra.gateways.secrets.ssm import SecretGroup, get_secret


class TokenCipherError(RuntimeError):
    pass


@lru_cache(maxsize=1)
def _get_cipher() -> Fernet:
    key = get_secret(SecretGroup.CRYPTO, "token-encryption-key").strip()
    if not key:
        raise TokenCipherError(
            "TOKEN_ENCRYPTION_KEY is not configured. "
            "Generate one with: python -c \"from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())\""
        )
    try:
        return Fernet(key.encode("utf-8"))
    except (ValueError, TypeError) as exc:
        raise TokenCipherError("TOKEN_ENCRYPTION_KEY is not a valid Fernet key") from exc


def encrypt(plaintext: str) -> str:
    if not plaintext:
        return ""
    return _get_cipher().encrypt(plaintext.encode("utf-8")).decode("utf-8")


def decrypt(ciphertext: str) -> str:
    if not ciphertext:
        return ""
    try:
        return _get_cipher().decrypt(ciphertext.encode("utf-8")).decode("utf-8")
    except InvalidToken as exc:
        raise TokenCipherError("Failed to decrypt token (invalid or tampered)") from exc
