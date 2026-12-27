"""
env.py — Leitura de variáveis de ambiente para o backend Auropost.

Variáveis obrigatórias levantam RuntimeError no cold start caso ausentes.
Variáveis opcionais têm defaults seguros.
"""

from __future__ import annotations

import os


def _require(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(
            f"Variável de ambiente obrigatória ausente: {name!r}. "
            "Verifique seu .env ou as variáveis de ambiente do Lambda."
        )
    return value


# ── AWS / Geral ───────────────────────────────────────────────────────
AWS_REGION: str = os.getenv("AWS_REGION", "sa-east-1")
STAGE: str = os.getenv("STAGE", "dev")

# ── Cognito ──────────────────────────────────────────────────────────
COGNITO_USER_POOL_ID: str = _require("COGNITO_USER_POOL_ID")
COGNITO_CLIENT_ID: str = _require("COGNITO_CLIENT_ID")
COGNITO_CLIENT_SECRET: str = os.getenv("COGNITO_CLIENT_SECRET", "")
COGNITO_DOMAIN: str = os.getenv("COGNITO_DOMAIN", "")

# URLs Cognito derivadas (sem _require — construídas das obrigatórias acima)
COGNITO_ISSUER: str = (
    f"https://cognito-idp.{AWS_REGION}.amazonaws.com/{COGNITO_USER_POOL_ID}"
)
JWKS_URL: str = f"{COGNITO_ISSUER}/.well-known/jwks.json"

# ── Database ─────────────────────────────────────────────────────────
def _normalize_db_url(url: str) -> str:
    """Garante dialect psycopg v3; SQLAlchemy usa psycopg2 se o URL for postgresql://."""
    for prefix in ("postgresql://", "postgres://"):
        if url.startswith(prefix):
            return "postgresql+psycopg://" + url[len(prefix):]
    return url


DATABASE_URL: str = _normalize_db_url(_require("DATABASE_URL"))

# ── Frontend / CORS ──────────────────────────────────────────────────
ALLOWED_ORIGINS: str = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173")
FRONTEND_URL: str = os.getenv("FRONTEND_URL", "http://localhost:5173")
_frontend_urls_raw: str = os.getenv("FRONTEND_URLS", "") or FRONTEND_URL
FRONTEND_URLS: list[str] = [
    u.strip().rstrip("/") for u in _frontend_urls_raw.split(",") if u.strip()
]
COOKIE_SECURE: bool = os.getenv("COOKIE_SECURE", "true").lower() == "true"
API_BASE_URL: str = os.getenv("API_BASE_URL", "http://localhost:8000").rstrip("/")

# ── S3 ───────────────────────────────────────────────────────────────
LOGO_BUCKET: str = os.getenv("LOGO_BUCKET", "")
LOGO_KEY_PREFIX: str = os.getenv("LOGO_KEY_PREFIX", "logos/")
S3_IMAGES_BUCKET: str = os.getenv("S3_IMAGES_BUCKET", "")
IDEA_REFERENCES_BUCKET: str = os.getenv("IDEA_REFERENCES_BUCKET", "")

# ── AI / LLM ─────────────────────────────────────────────────────────
LLM_TEXT_PROVIDER: str = os.getenv("LLM_TEXT_PROVIDER", "openai")
OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
ANTHROPIC_MODEL: str = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-20250514")
GPT_IMAGE_MODEL: str = os.getenv("GPT_IMAGE_MODEL", "gpt-image-1")
IMAGE_PROVIDER: str = os.getenv("IMAGE_PROVIDER", "gemini")
IMAGE_BATCH_SIZE: int = int(os.getenv("IMAGE_BATCH_SIZE", "2"))
OUTPAINT_MODEL: str = os.getenv("OUTPAINT_MODEL", "gpt-image-1")

# ── SQS ──────────────────────────────────────────────────────────────
DEMO_GEN_QUEUE_URL: str = os.getenv("DEMO_GEN_QUEUE_URL", "")
EMAIL_QUEUE_URL: str = os.getenv("EMAIL_QUEUE_URL", "")

# ── SES ──────────────────────────────────────────────────────────────
SES_FROM_ADDRESS: str = os.getenv("SES_FROM_ADDRESS", "noreply@auropost.app")

# ── Stripe ───────────────────────────────────────────────────────────
STRIPE_SECRET_KEY: str = os.getenv("STRIPE_SECRET_KEY", "")
STRIPE_PUBLISHABLE_KEY: str = os.getenv("STRIPE_PUBLISHABLE_KEY", "")
STRIPE_WEBHOOK_SECRET: str = os.getenv("STRIPE_WEBHOOK_SECRET", "")

# ── Smartcrop / image adaptation ─────────────────────────────────────
SMARTCROP_FALLBACK_THRESHOLD: float = float(
    os.getenv("SMARTCROP_FALLBACK_THRESHOLD", "0.5")
)
