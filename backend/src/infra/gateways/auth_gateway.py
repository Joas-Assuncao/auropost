"""
AuthGateway — wrapper das operações Cognito usadas pelos usecases de auth.

Isola os usecases do SDK boto3 e das particularidades do Cognito.
Adaptado para o fluxo Auropost: admin_initiate_auth + admin_confirm_sign_up
+ admin_update_user_attributes.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import logging
from dataclasses import dataclass

import httpx
from jose import jwt as jose_jwt

from src.application.errors.http.unauthorized import Unauthorized
from src.infra.clients.cognito_client import get_cognito_client
from src.kernel.di.injectable import injectable
from src.shared.config.app_config import AppConfig

logger = logging.getLogger(__name__)


# ── Result types ─────────────────────────────────────────────────────

@dataclass
class LoginResult:
    id_token: str
    refresh_token: str
    sub: str
    email: str


@dataclass
class RefreshResult:
    id_token: str
    expires_in: int
    refresh_token: str


@dataclass
class OAuthTokens:
    id_token: str
    refresh_token: str


@dataclass
class RegisterResult:
    cognito_sub: str


# ── Gateway ───────────────────────────────────────────────────────────

@injectable
class AuthGateway:
    def __init__(self, config: AppConfig) -> None:
        self.config = config
        self._client = get_cognito_client(config.app.aws_region)

    # ── Internal ──────────────────────────────────────────────────────

    def _secret_hash(self, username: str) -> str:
        """Calcula o SECRET_HASH exigido pelo Cognito quando há client secret."""
        secret = self.config.auth.cognito.client.secret
        if not secret:
            return ""
        key = secret.encode("utf-8")
        msg = (username + self.config.auth.cognito.client.id).encode("utf-8")
        digest = hmac.new(key, msg, digestmod=hashlib.sha256).digest()
        return base64.b64encode(digest).decode()

    # ── Public API ────────────────────────────────────────────────────

    def login(self, email: str, password: str) -> LoginResult:
        """
        Autentica via ADMIN_USER_PASSWORD_AUTH (requer permissão IAM no Lambda).
        Lança ClientError capturado pelo map_cognito_error no adapter.
        """
        auth_params: dict = {
            "USERNAME": email,
            "PASSWORD": password,
        }
        secret = self.config.auth.cognito.client.secret
        if secret:
            auth_params["SECRET_HASH"] = self._secret_hash(email)

        response = self._client.admin_initiate_auth(
            UserPoolId=self.config.auth.cognito.pool.id,
            ClientId=self.config.auth.cognito.client.id,
            AuthFlow="ADMIN_USER_PASSWORD_AUTH",
            AuthParameters=auth_params,
        )
        auth_result = response.get("AuthenticationResult", {})
        id_token = auth_result.get("IdToken", "")
        refresh_token = auth_result.get("RefreshToken", "")

        payload = jose_jwt.get_unverified_claims(id_token)
        return LoginResult(
            id_token=id_token,
            refresh_token=refresh_token,
            sub=payload.get("sub", ""),
            email=payload.get("email", email),
        )

    def register(self, email: str, password: str) -> RegisterResult:
        """
        Cria novo usuário via sign_up + admin_confirm_sign_up.
        O nome é salvo apenas no banco (não enviado ao Cognito).
        Retorna cognito_sub.
        Lança ClientError (UsernameExistsException, InvalidPasswordException, etc.).
        """
        sign_up_params: dict = {
            "ClientId": self.config.auth.cognito.client.id,
            "Username": email,
            "Password": password,
            "UserAttributes": [
                {"Name": "email", "Value": email},
            ],
        }
        secret = self.config.auth.cognito.client.secret
        if secret:
            sign_up_params["SecretHash"] = self._secret_hash(email)

        response = self._client.sign_up(**sign_up_params)
        cognito_sub = response["UserSub"]

        # Auto-confirma o usuário (sem email de verificação)
        self._client.admin_confirm_sign_up(
            UserPoolId=self.config.auth.cognito.pool.id,
            Username=email,
        )

        return RegisterResult(cognito_sub=cognito_sub)

    def refresh(self, refresh_token: str, expired_id_token: str) -> RefreshResult:
        """
        Renova o id_token via REFRESH_TOKEN_AUTH. O sub do token expirado é
        necessário para o SECRET_HASH. Lança ClientError (mapeado no adapter).
        """
        try:
            sub = jose_jwt.get_unverified_claims(expired_id_token).get("sub", "")
        except Exception as exc:
            raise Unauthorized("Invalid token") from exc

        auth_params: dict = {"REFRESH_TOKEN": refresh_token}
        if self.config.auth.cognito.client.secret:
            auth_params["SECRET_HASH"] = self._secret_hash(sub)

        response = self._client.admin_initiate_auth(
            UserPoolId=self.config.auth.cognito.pool.id,
            ClientId=self.config.auth.cognito.client.id,
            AuthFlow="REFRESH_TOKEN_AUTH",
            AuthParameters=auth_params,
        )
        auth_result = response.get("AuthenticationResult", {})
        return RefreshResult(
            id_token=auth_result.get("IdToken", ""),
            expires_in=auth_result.get("ExpiresIn", 3600),
            refresh_token=refresh_token,
        )

    def exchange_code_for_tokens(self, code: str, redirect_uri: str) -> OAuthTokens:
        """Troca o authorization code do Hosted UI (Google) por tokens no endpoint /oauth2/token."""
        client_id = self.config.auth.cognito.client.id
        secret = self.config.auth.cognito.client.secret
        data = {
            "grant_type": "authorization_code",
            "client_id": client_id,
            "code": code,
            "redirect_uri": redirect_uri,
        }
        try:
            with httpx.Client() as client:
                response = client.post(
                    f"https://{self.config.auth.cognito.domain}/oauth2/token",
                    data=data,
                    headers={"Content-Type": "application/x-www-form-urlencoded"},
                    auth=(client_id, secret) if secret else None,
                )
                response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise Unauthorized("Failed to exchange authorization code") from exc

        tokens = response.json()
        return OAuthTokens(
            id_token=tokens.get("id_token", ""),
            refresh_token=tokens.get("refresh_token", ""),
        )

    @staticmethod
    def unverified_claims(id_token: str) -> dict | None:
        try:
            return jose_jwt.get_unverified_claims(id_token)
        except Exception:
            return None

    def update_db_user_id(self, email: str, db_user_id: str) -> None:
        """
        Seta o atributo custom:db_user_id no Cognito para injeção via JWT claims.
        Non-fatal: falha é logada mas não interrompe o fluxo.
        """
        try:
            self._client.admin_update_user_attributes(
                UserPoolId=self.config.auth.cognito.pool.id,
                Username=email,
                UserAttributes=[
                    {"Name": "custom:db_user_id", "Value": db_user_id},
                    {"Name": "email_verified", "Value": "true"},
                ],
            )
        except Exception:
            logger.warning(
                "Falha ao setar custom:db_user_id para %s (non-fatal)", email
            )
