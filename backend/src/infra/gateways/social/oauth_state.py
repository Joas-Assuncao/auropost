"""Signed state token used to bind an OAuth round-trip to a workspace and
prevent CSRF. Implemented as a short-lived JWT (HS256).
"""
from __future__ import annotations

import time
import uuid
from dataclasses import dataclass

from jose import JWTError, jwt

from src.infra.gateways.social import config as social_config


class OAuthStateError(ValueError):
    pass


@dataclass
class StatePayload:
    workspace_id: uuid.UUID
    platform: str
    nonce: str
    code_verifier: str | None = None
    origin: str | None = None
    return_path: str | None = None


def _secret() -> str:
    value = social_config.get_oauth_state_secret()
    if not value:
        raise OAuthStateError("OAUTH_STATE_SECRET is not configured")
    return value


def issue_state(
    workspace_id: uuid.UUID,
    platform: str,
    code_verifier: str | None = None,
    origin: str | None = None,
    return_path: str | None = None,
) -> str:
    now = int(time.time())
    payload = {
        "ws": str(workspace_id),
        "pl": platform,
        "n": uuid.uuid4().hex,
        "iat": now,
        "exp": now + social_config.OAUTH_STATE_TTL_SECONDS,
    }
    if code_verifier:
        payload["cv"] = code_verifier
    if origin:
        payload["o"] = origin
    if return_path:
        payload["rp"] = return_path
    return jwt.encode(payload, _secret(), algorithm="HS256")


def verify_state(token: str) -> StatePayload:
    try:
        decoded = jwt.decode(token, _secret(), algorithms=["HS256"])
    except JWTError as exc:
        raise OAuthStateError("invalid or expired state") from exc
    try:
        return StatePayload(
            workspace_id=uuid.UUID(decoded["ws"]),
            platform=decoded["pl"],
            nonce=decoded["n"],
            code_verifier=decoded.get("cv"),
            origin=decoded.get("o"),
            return_path=decoded.get("rp"),
        )
    except (KeyError, ValueError) as exc:
        raise OAuthStateError("malformed state payload") from exc
