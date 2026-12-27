"""Integração do entrypoint src/main/functions/idea/api.py."""

from __future__ import annotations

import json
import uuid
from unittest.mock import MagicMock, patch

from sqlalchemy.orm import Session

from src.kernel.di.registry import Registry

Registry.get_instance().register_factory(Session, MagicMock)

with patch("src.infra.database.session.init_session_factory"):
    from src.application.usecases.idea.create_reference_upload_url_usecase import (
        ReferenceUploadUrl,
    )
    from src.main.functions.idea.api import handler

_USER = str(uuid.uuid4())
_PKG = "src.application.usecases.idea"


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


class TestIdeaApi:
    def test_create_returns_201(self):
        with patch(f"{_PKG}.create_idea_usecase.CreateIdeaUseCase.execute", return_value={"id": "1"}) as execute:
            result = handler(
                _event("POST", "/ideas", {"workspace_id": str(uuid.uuid4()), "title": "t", "description": "d", "priority": "high"}),
                None,
            )

        assert result["statusCode"] == 201
        assert json.loads(result["body"]) == {"id": "1"}
        assert execute.call_args.args[0].priority == "high"

    def test_create_rejects_invalid_priority(self):
        result = handler(
            _event("POST", "/ideas", {"workspace_id": str(uuid.uuid4()), "title": "t", "description": "d", "priority": "nope"}),
            None,
        )

        assert result["statusCode"] == 400

    def test_update_forwards_only_non_null_fields(self):
        idea_id = str(uuid.uuid4())
        with patch(f"{_PKG}.update_idea_usecase.UpdateIdeaUseCase.execute", return_value={}) as execute:
            result = handler(_event("PATCH", f"/ideas/{idea_id}", {"title": "x", "priority": "low"}), None)

        assert result["statusCode"] == 200
        sent = execute.call_args.args[0]
        assert sent.idea_id == idea_id
        assert sent.changes == {"title": "x", "priority": "low"}

    def test_update_status_route(self):
        idea_id = str(uuid.uuid4())
        with patch(f"{_PKG}.update_idea_status_usecase.UpdateIdeaStatusUseCase.execute", return_value={}) as execute:
            result = handler(_event("PATCH", f"/ideas/{idea_id}/status", {"status": "approved"}), None)

        assert result["statusCode"] == 200
        assert execute.call_args.args[0].status == "approved"

    def test_delete_returns_204_with_empty_body(self):
        with patch(f"{_PKG}.delete_idea_usecase.DeleteIdeaUseCase.execute"):
            result = handler(_event("DELETE", f"/ideas/{uuid.uuid4()}"), None)

        assert result["statusCode"] == 204
        assert result["body"] == ""

    def test_presigned_url_returns_201_contract(self):
        file_id = uuid.uuid4()
        with patch(
            f"{_PKG}.create_reference_upload_url_usecase.CreateReferenceUploadUrlUseCase.execute",
            return_value=ReferenceUploadUrl("https://put", "k", "b", file_id, 300),
        ):
            result = handler(
                _event(
                    "POST",
                    f"/ideas/{uuid.uuid4()}/reference-files/presigned-url",
                    {"file_name": "a.png", "file_type": "image/png", "file_size": 10},
                ),
                None,
            )

        assert result["statusCode"] == 201
        assert json.loads(result["body"]) == {
            "upload_url": "https://put",
            "s3_key": "k",
            "s3_bucket": "b",
            "file_id": str(file_id),
            "expires_in": 300,
        }
