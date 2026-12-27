"""GoogleAuthUrlUseCase — monta a URL do Hosted UI do Cognito para login com Google."""

from __future__ import annotations

import urllib.parse
from dataclasses import dataclass

from src.infra.gateways.auth.origin_state import sign_origin
from src.kernel.di.injectable import injectable
from src.shared.config.app_config import AppConfig
from src.shared.config.env import API_BASE_URL

GOOGLE_CALLBACK_PATH = "/auth/google/callback"


@dataclass
class GoogleAuthUrlInput:
    origin: str | None = None


@injectable
class GoogleAuthUrlUseCase:
    def __init__(self, config: AppConfig) -> None:
        self.config = config

    def execute(self, input: GoogleAuthUrlInput) -> str:
        params = {
            "identity_provider": "Google",
            "redirect_uri": f"{API_BASE_URL}{GOOGLE_CALLBACK_PATH}",
            "response_type": "code",
            "client_id": self.config.auth.cognito.client.id,
            "scope": "openid email profile",
        }
        if input.origin:
            params["state"] = sign_origin(input.origin)
        return f"https://{self.config.auth.cognito.domain}/oauth2/authorize?{urllib.parse.urlencode(params)}"
