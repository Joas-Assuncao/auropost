"""
AppConfig — configuração centralizada e injetável.

Única fonte de verdade para configurações, injetada automaticamente
pelo Registry em qualquer classe que declare `config: AppConfig` no __init__.

Uso:
    @injectable
    class MyGateway:
        def __init__(self, config: AppConfig) -> None:
            self.pool_id = config.auth.cognito.pool.id
            self.cookie_secure = config.app.cookie_secure
"""

from __future__ import annotations

from dataclasses import dataclass

from src.kernel.di.injectable import injectable
from src.shared.config import env

# ── Cognito ──────────────────────────────────────────────────────────

@dataclass(frozen=True)
class CognitoClientConfig:
    id: str
    secret: str


@dataclass(frozen=True)
class CognitoPoolConfig:
    id: str
    region: str
    issuer: str
    jwks_url: str


@dataclass(frozen=True)
class CognitoConfig:
    client: CognitoClientConfig
    pool: CognitoPoolConfig
    domain: str


@dataclass(frozen=True)
class AuthConfig:
    cognito: CognitoConfig


# ── Database ─────────────────────────────────────────────────────────

@dataclass(frozen=True)
class DatabaseConfig:
    url: str


# ── App ──────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class AppSettings:
    stage: str
    aws_region: str
    allowed_origins: list[str]
    frontend_urls: list[str]
    cookie_secure: bool


# ── AppConfig ─────────────────────────────────────────────────────────

@injectable
class AppConfig:
    """
    Carregada uma única vez por Lambda (cold start).
    Imutável após construção.
    """

    auth: AuthConfig
    db: DatabaseConfig
    app: AppSettings

    def __init__(self) -> None:
        self.auth = AuthConfig(
            cognito=CognitoConfig(
                client=CognitoClientConfig(
                    id=env.COGNITO_CLIENT_ID,
                    secret=env.COGNITO_CLIENT_SECRET,
                ),
                pool=CognitoPoolConfig(
                    id=env.COGNITO_USER_POOL_ID,
                    region=env.AWS_REGION,
                    issuer=env.COGNITO_ISSUER,
                    jwks_url=env.JWKS_URL,
                ),
                domain=env.COGNITO_DOMAIN,
            )
        )
        self.db = DatabaseConfig(url=env.DATABASE_URL)
        self.app = AppSettings(
            stage=env.STAGE,
            aws_region=env.AWS_REGION,
            allowed_origins=[
                o.strip() for o in env.ALLOWED_ORIGINS.split(",") if o.strip()
            ],
            frontend_urls=env.FRONTEND_URLS,
            cookie_secure=env.COOKIE_SECURE,
        )
