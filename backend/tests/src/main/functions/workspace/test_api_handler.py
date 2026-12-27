"""Integração do entrypoint src/main/functions/workspace/api.py."""

from __future__ import annotations

import json
import uuid
from unittest.mock import MagicMock, patch

from sqlalchemy.orm import Session

from src.kernel.di.registry import Registry

Registry.get_instance().register_factory(Session, MagicMock)

with patch("src.infra.database.session.init_session_factory"):
    from src.application.usecases.workspace.create_workspace_usecase import (
        WorkspaceSummary,
    )
    from src.main.functions.workspace.api import handler

_USER = str(uuid.uuid4())


def _event(method: str, path: str, body: dict | None = None) -> dict:
    return {
        "requestContext": {
            "http": {"method": method, "path": path},
            "authorizer": {"jwt": {"claims": {"custom:db_user_id": _USER}}},
        },
        "rawPath": path,
        "headers": {"content-type": "application/json"},
        "body": json.dumps(body) if body is not None else None,
        "cookies": [],
        "pathParameters": None,
        "queryStringParameters": None,
    }


def _summary() -> WorkspaceSummary:
    return WorkspaceSummary(id=uuid.uuid4(), name="Brand", industry="fashion", organization_id=uuid.uuid4())


class TestWorkspaceApi:
    def test_create_returns_201_with_contract(self):
        summary = _summary()
        with patch(
            "src.application.usecases.workspace.create_workspace_usecase.CreateWorkspaceUseCase.execute",
            return_value=summary,
        ) as execute:
            result = handler(_event("POST", "/workspaces", {"name": "Brand", "industry": "fashion"}), None)

        assert result["statusCode"] == 201
        assert json.loads(result["body"]) == {
            "id": str(summary.id),
            "name": "Brand",
            "industry": "fashion",
            "organization_id": str(summary.organization_id),
        }
        assert execute.call_args.args[0].account_id == _USER

    def test_create_validates_body(self):
        result = handler(_event("POST", "/workspaces", {"name": ""}), None)

        assert result["statusCode"] == 400
        assert json.loads(result["body"])["code"] == "VALIDATION"

    def test_update_forwards_only_explicit_fields(self):
        ws_id = str(uuid.uuid4())
        with patch(
            "src.application.usecases.workspace.update_workspace_usecase.UpdateWorkspaceUseCase.execute",
            return_value=_summary(),
        ) as execute:
            result = handler(_event("PATCH", f"/workspaces/{ws_id}", {"positioning": "Premium"}), None)

        assert result["statusCode"] == 200
        sent = execute.call_args.args[0]
        assert sent.workspace_id == ws_id
        assert sent.changes == {"positioning": "Premium"}

    def test_get_and_list_routes_still_wired(self):
        with patch(
            "src.application.usecases.workspace.list_usecase.ListWorkspacesUseCase.execute", return_value=[]
        ):
            result = handler(_event("GET", "/workspaces"), None)

        assert result["statusCode"] == 200
        assert json.loads(result["body"]) == {"workspaces": []}
