"""Integração do entrypoint src/main/functions/media/api.py."""

from __future__ import annotations

import json
import uuid
from unittest.mock import MagicMock, patch

from sqlalchemy.orm import Session

from src.kernel.di.registry import Registry

Registry.get_instance().register_factory(Session, MagicMock)

with patch("src.infra.database.session.init_session_factory"):
    from src.main.functions.media.api import handler

_USER = str(uuid.uuid4())
_PKG = "src.application.usecases.media.anchor_usecases"


def _event(method: str, path: str, body: dict | None = None, auth: bool = True) -> dict:
    claims = {"custom:db_user_id": _USER, "email": "user@example.com"}
    return {
        "requestContext": {
            "http": {"method": method, "path": path},
            "authorizer": {"jwt": {"claims": claims}} if auth else {},
        },
        "rawPath": path,
        "headers": {"content-type": "application/json"},
        "body": json.dumps(body) if body is not None else None,
        "cookies": [],
        "pathParameters": None,
        "queryStringParameters": None,
    }


class TestMediaApi:
    def test_upload_url_forwards_body(self):
        with patch(f"{_PKG}.CreateAnchorUploadUrlUseCase.execute", return_value={"upload_url": "u", "anchor_url": "a"}) as execute:
            result = handler(
                _event("POST", "/media/anchor-upload-url", {"workspace_id": "ws1", "content_type": "image/png"}),
                None,
            )

        assert result["statusCode"] == 200
        assert json.loads(result["body"]) == {"upload_url": "u", "anchor_url": "a"}
        sent = execute.call_args.args[0]
        assert (sent.workspace_id, sent.content_type) == ("ws1", "image/png")

    def test_confirm_forwards_body(self):
        with patch(f"{_PKG}.ConfirmAnchorUseCase.execute", return_value={"anchor_status": "processing"}) as execute:
            result = handler(
                _event("POST", "/media/anchor-confirm", {"workspace_id": "ws1", "anchor_url": "https://cdn/a.png"}),
                None,
            )

        assert result["statusCode"] == 200
        sent = execute.call_args.args[0]
        assert (sent.workspace_id, sent.anchor_url) == ("ws1", "https://cdn/a.png")

    def test_delete_forwards_body(self):
        with patch(f"{_PKG}.DeleteAnchorUseCase.execute", return_value={"ok": True}) as execute:
            result = handler(_event("DELETE", "/media/anchor", {"workspace_id": "ws1"}), None)

        assert result["statusCode"] == 200
        assert json.loads(result["body"]) == {"ok": True}
        assert execute.call_args.args[0].workspace_id == "ws1"

    def test_requires_auth(self):
        assert handler(
            _event("POST", "/media/anchor-upload-url", {"workspace_id": "ws1", "content_type": "image/png"}, auth=False),
            None,
        )["statusCode"] == 401
