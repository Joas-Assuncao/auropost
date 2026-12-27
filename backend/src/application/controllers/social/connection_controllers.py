"""Controllers de conexão OAuth social — connect (privado), callback (público), disconnect (privado)."""

from __future__ import annotations

import logging
import urllib.parse

from pydantic import BaseModel

from src.application.contracts.controller import Controller, Response, SyncController
from src.application.usecases.social.build_connect_url_usecase import (
    BuildConnectUrlInput,
    BuildConnectUrlUseCase,
)
from src.application.usecases.social.connect_callback_usecase import (
    ConnectCallbackInput,
    ConnectCallbackUseCase,
)
from src.application.usecases.social.disconnect_account_usecase import (
    DisconnectAccountInput,
    DisconnectAccountUseCase,
)
from src.infra.gateways.auth.origin_state import pick_frontend_url
from src.infra.gateways.social.oauth_state import OAuthStateError, verify_state
from src.kernel.di.injectable import injectable
from src.shared.config.app_config import AppConfig

logger = logging.getLogger(__name__)


class _WorkspacePlatformParams(BaseModel):
    workspace_id: str
    platform: str


class _PlatformParams(BaseModel):
    platform: str


class _ConnectQuery(BaseModel):
    origin: str | None = None
    return_path: str | None = None


class _CallbackQuery(BaseModel):
    code: str | None = None
    state: str | None = None
    error: str | None = None
    error_description: str | None = None


@injectable
class SocialConnectStartController(SyncController):
    requires_auth = True
    params_schema = _WorkspacePlatformParams
    query_schema = _ConnectQuery

    def __init__(self, build_connect_url_usecase: BuildConnectUrlUseCase) -> None:
        self.usecase = build_connect_url_usecase

    def handle(self, body, params: _WorkspacePlatformParams, query: _ConnectQuery, account_id, _cookies=None) -> Response:
        url = self.usecase.execute(
            BuildConnectUrlInput(
                workspace_id=params.workspace_id,
                platform=params.platform,
                account_id=account_id,
                origin=query.origin,
                return_path=query.return_path,
            )
        )
        return Response(status_code=200, body={"url": url})


@injectable
class SocialConnectCallbackController(Controller):
    requires_auth = False
    params_schema = _PlatformParams
    query_schema = _CallbackQuery

    def __init__(self, connect_callback_usecase: ConnectCallbackUseCase, config: AppConfig) -> None:
        self.usecase = connect_callback_usecase
        self.config = config

    def _frontend(self, origin: str | None) -> str:
        return pick_frontend_url(origin, self.config.app.frontend_urls).rstrip("/")

    @staticmethod
    def _with_query(base: str, return_path: str | None, fallback_path: str, **params: str) -> str:
        if return_path:
            sep = "&" if "?" in return_path else "?"
            return f"{base}{return_path}{sep}" + urllib.parse.urlencode(params)
        return f"{base}{fallback_path}?" + urllib.parse.urlencode(params)

    async def handle(self, body, params: _PlatformParams, query: _CallbackQuery, account_id, _cookies=None) -> Response:
        peeked = None
        if query.state:
            try:
                peeked = verify_state(query.state)
            except OAuthStateError:
                peeked = None
        base = self._frontend(peeked.origin if peeked else None)
        return_path = peeked.return_path if peeked else None

        if query.error:
            logger.warning("[social_callback] platform=%s provider_error=%s", params.platform, query.error_description or query.error)
            return Response.redirect(self._with_query(base, return_path, "/", error=query.error_description or query.error))
        if not query.code or not query.state:
            logger.warning("[social_callback] platform=%s missing code or state", params.platform)
            return Response.redirect(self._with_query(base, return_path, "/", error="missing code or state"))

        try:
            result = await self.usecase.execute(
                ConnectCallbackInput(platform=params.platform, code=query.code, state=query.state)
            )
        except Exception as exc:  # noqa: BLE001 — qualquer falha vira redirect com erro (semântica do legacy)
            logger.exception("[social_callback] platform=%s failed", params.platform)
            return Response.redirect(self._with_query(base, return_path, "/", error=str(exc)))

        base = self._frontend(result.origin)
        return Response.redirect(
            self._with_query(
                base,
                result.return_path,
                f"/workspaces/{result.workspace_id}/integrations",
                connected=params.platform,
            )
        )


@injectable
class SocialAccountDisconnectController(SyncController):
    requires_auth = True
    params_schema = _WorkspacePlatformParams

    def __init__(self, disconnect_account_usecase: DisconnectAccountUseCase) -> None:
        self.usecase = disconnect_account_usecase

    def handle(self, body, params: _WorkspacePlatformParams, query, account_id, _cookies=None) -> Response:
        removed = self.usecase.execute(
            DisconnectAccountInput(workspace_id=params.workspace_id, platform=params.platform, account_id=account_id)
        )
        return Response(status_code=200, body={"disconnected": removed})
