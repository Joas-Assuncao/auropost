"""Integração do entrypoint src/main/functions/user/api.py."""

from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime
from unittest.mock import MagicMock, patch

from sqlalchemy.orm import Session

from src.kernel.di.registry import Registry

Registry.get_instance().register_factory(Session, MagicMock)

with patch("src.infra.database.session.init_session_factory"):
    from src.main.functions.user.api import handler

_USER = str(uuid.uuid4())


def _event(method: str, path: str, auth: bool = True) -> dict:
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
        "queryStringParameters": None,
    }


class TestUserApi:
    def test_export_returns_usecase_payload(self):
        with patch(
            "src.application.usecases.user.export_user_data_usecase.ExportUserDataUseCase.execute",
            return_value={"user_id": _USER, "personas": []},
        ) as execute:
            result = handler(_event("GET", "/user/data-export"), None)

        assert result["statusCode"] == 200
        assert json.loads(result["body"]) == {"user_id": _USER, "personas": []}
        assert execute.call_args.args[0].account_id == _USER

    def test_delete_returns_deleted_contract(self):
        with patch(
            "src.application.usecases.user.delete_user_data_usecase.DeleteUserDataUseCase.execute",
            return_value=datetime(2026, 2, 3, tzinfo=UTC),
        ):
            result = handler(_event("DELETE", "/user/data"), None)

        assert result["statusCode"] == 200
        assert json.loads(result["body"]) == {"deleted": True, "deleted_at": "2026-02-03T00:00:00+00:00"}

    def test_routes_require_auth(self):
        assert handler(_event("GET", "/user/data-export", auth=False), None)["statusCode"] == 401
        assert handler(_event("DELETE", "/user/data", auth=False), None)["statusCode"] == 401
