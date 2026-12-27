"""Configuration values for OAuth integrations with social platforms."""
from __future__ import annotations

import os

from src.infra.gateways.secrets.ssm import SecretGroup, get_secret

_GRAPH_VERSION = "v19.0"
_GRAPH_BASE = f"https://graph.facebook.com/{_GRAPH_VERSION}"

_INSTAGRAM_GRAPH_VERSION = "v21.0"
INSTAGRAM_GRAPH_BASE = f"https://graph.instagram.com/{_INSTAGRAM_GRAPH_VERSION}"

OAUTH_STATE_TTL_SECONDS = int(os.getenv("OAUTH_STATE_TTL_SECONDS", "600"))

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

# instagram_business_manage_insights ainda não foi aprovado pela Meta para o
# app de produção — pedir esse escopo em prod quebra a conexão do usuário.
# Habilitado só nos stages abaixo até a revisão da Meta ser concluída.
_INSIGHTS_SCOPE_ENABLED_STAGES = {"dev"}


def instagram_insights_scope_enabled() -> bool:
    return os.getenv("STAGE", "dev") in _INSIGHTS_SCOPE_ENABLED_STAGES


# --- lazy getters (resolved at call time, cached by SSM module) ---


def get_meta_client_id() -> str:
    return get_secret(SecretGroup.OAUTH, "meta-client-id")


def get_meta_client_secret() -> str:
    return get_secret(SecretGroup.OAUTH, "meta-client-secret")


def get_instagram_client_id() -> str:
    return get_secret(SecretGroup.OAUTH, "instagram-client-id")


def get_instagram_client_secret() -> str:
    return get_secret(SecretGroup.OAUTH, "instagram-client-secret")


def get_linkedin_client_id() -> str:
    return get_secret(SecretGroup.OAUTH, "linkedin-client-id")


def get_linkedin_client_secret() -> str:
    return get_secret(SecretGroup.OAUTH, "linkedin-client-secret")


def get_twitter_client_id() -> str:
    return get_secret(SecretGroup.OAUTH, "twitter-client-id")


def get_twitter_client_secret() -> str:
    return get_secret(SecretGroup.OAUTH, "twitter-client-secret")


def get_oauth_state_secret() -> str:
    return get_secret(SecretGroup.CRYPTO, "oauth-state-secret")


def resolve_api_base_url(request=None) -> str:
    if request is not None:
        return str(request.base_url).rstrip("/")
    return API_BASE_URL.rstrip("/")


def callback_url(platform: str, base_url: str | None = None) -> str:
    base = (base_url or API_BASE_URL).rstrip("/")
    return f"{base}/integrations/oauth/{platform}/callback"
