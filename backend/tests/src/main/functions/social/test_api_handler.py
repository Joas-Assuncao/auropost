"""Integração do entrypoint src/main/functions/social/api.py."""

from __future__ import annotations

import json
import uuid
from unittest.mock import AsyncMock, MagicMock, patch

from sqlalchemy.orm import Session

from src.kernel.di.registry import Registry

Registry.get_instance().register_factory(Session, MagicMock)

with patch("src.infra.database.session.init_session_factory"):
    from src.application.usecases.social.connect_callback_usecase import (
        ConnectCallbackResult,
    )
    from src.infra.gateways.social.oauth_state import StatePayload
    from src.main.functions.social.api import handler

_USER = str(uuid.uuid4())
_WS = str(uuid.uuid4())
_CB = "src.application.usecases.social.connect_callback_usecase.ConnectCallbackUseCase.execute"
_PEEK = "src.application.controllers.social.connection_controllers.verify_state"


def _event(method: str, path: str, query: dict | None = None, auth: bool = True) -> dict:
    return {
        "requestContext": {
            "http": {"method": method, "path": path},
            "authorizer": {"jwt": {"claims": {"custom:db_user_id": _USER}}} if auth else {},
        },
        "rawPath": path,
        "headers": {},
        "body": None,
        "cookies": [],
        "pathParameters": None,
        "queryStringParameters": query,
    }


def _peeked(origin="http://localhost:5173", return_path=None) -> StatePayload:
    return StatePayload(workspace_id=uuid.UUID(_WS), platform="instagram", nonce="n", origin=origin, return_path=return_path)


class TestSocialApi:
    def test_connect_start_returns_url(self):
        with patch(
            "src.application.usecases.social.build_connect_url_usecase.BuildConnectUrlUseCase.execute",
            return_value="https://provider/auth",
        ) as execute:
            result = handler(
                _event("GET", f"/workspaces/{_WS}/integrations/instagram/connect", {"origin": "http://localhost:5173"}),
                None,
            )

        assert result["statusCode"] == 200
        assert json.loads(result["body"]) == {"url": "https://provider/auth"}
        sent = execute.call_args.args[0]
        assert (sent.workspace_id, sent.platform, sent.origin) == (_WS, "instagram", "http://localhost:5173")

    def test_connect_start_requires_auth(self):
        assert handler(_event("GET", f"/workspaces/{_WS}/integrations/instagram/connect", auth=False), None)["statusCode"] == 401

    def test_callback_success_redirects_to_integrations(self):
        with patch(_CB, new=AsyncMock(return_value=ConnectCallbackResult(uuid.UUID(_WS), None, None))), \
                patch(_PEEK, return_value=_peeked()):
            result = handler(_event("GET", "/integrations/oauth/instagram/callback", {"code": "c", "state": "s"}, auth=False), None)

        assert result["statusCode"] == 302
        assert result["headers"]["Location"] == f"http://localhost:5173/workspaces/{_WS}/integrations?connected=instagram"

    def test_callback_success_honours_return_path(self):
        with patch(_CB, new=AsyncMock(return_value=ConnectCallbackResult(uuid.UUID(_WS), "http://localhost:5173", "/onboarding?step=4"))), \
                patch(_PEEK, return_value=_peeked()):
            result = handler(_event("GET", "/integrations/oauth/instagram/callback", {"code": "c", "state": "s"}, auth=False), None)

        assert result["headers"]["Location"] == "http://localhost:5173/onboarding?step=4&connected=instagram"

    def test_callback_provider_error_redirects_with_error(self):
        with patch(_PEEK, return_value=_peeked(return_path="/back")), patch(_CB) as execute:
            result = handler(
                _event("GET", "/integrations/oauth/instagram/callback", {"state": "s", "error": "access_denied"}, auth=False),
                None,
            )

        assert result["statusCode"] == 302
        assert result["headers"]["Location"] == "http://localhost:5173/back?error=access_denied"
        execute.assert_not_called()

    def test_callback_missing_code_redirects_with_error(self):
        result = handler(_event("GET", "/integrations/oauth/instagram/callback", None, auth=False), None)

        assert result["statusCode"] == 302
        assert result["headers"]["Location"] == "http://localhost:5173/?error=missing+code+or+state"

    def test_callback_usecase_failure_redirects_with_message(self):
        with patch(_CB, new=AsyncMock(side_effect=RuntimeError("token exchange failed"))), \
                patch(_PEEK, return_value=_peeked()):
            result = handler(_event("GET", "/integrations/oauth/instagram/callback", {"code": "c", "state": "s"}, auth=False), None)

        assert result["statusCode"] == 302
        assert result["headers"]["Location"] == "http://localhost:5173/?error=token+exchange+failed"

    def test_disconnect_returns_flag(self):
        with patch(
            "src.application.usecases.social.disconnect_account_usecase.DisconnectAccountUseCase.execute",
            return_value=True,
        ):
            result = handler(_event("DELETE", f"/workspaces/{_WS}/integrations/linkedin"), None)

        assert result["statusCode"] == 200
        assert json.loads(result["body"]) == {"disconnected": True}
