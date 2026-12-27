"""Integração do entrypoint src/main/functions/approval/api.py."""

from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime
from unittest.mock import MagicMock, patch

from sqlalchemy.orm import Session

from src.kernel.di.registry import Registry

Registry.get_instance().register_factory(Session, MagicMock)

with patch("src.infra.database.session.init_session_factory"):
    from src.application.usecases.external_link.create_external_link_usecase import (
        ExternalLinkCreated,
    )
    from src.application.usecases.external_link.decide_external_link_usecase import (
        ExternalDecision,
    )
    from src.main.functions.approval.api import handler

_USER = str(uuid.uuid4())
_SCHEDULE = str(uuid.uuid4())


def _event(method: str, path: str, body: dict | None = None, auth: bool = True) -> dict:
    return {
        "requestContext": {
            "http": {"method": method, "path": path},
            "authorizer": {"jwt": {"claims": {"custom:db_user_id": _USER}}} if auth else {},
        },
        "rawPath": path,
        "headers": {"content-type": "application/json"},
        "body": json.dumps(body) if body is not None else None,
        "cookies": [],
        "pathParameters": None,
        "queryStringParameters": None,
    }


class TestApprovalApi:
    def test_assign_approvers_wraps_result(self):
        uid = str(uuid.uuid4())
        with patch(
            "src.application.usecases.approval.assign_approvers_usecase.AssignApproversUseCase.execute",
            return_value=[{"id": "a"}],
        ) as execute:
            result = handler(_event("POST", f"/schedules/{_SCHEDULE}/approvers", {"user_ids": [uid]}), None)

        assert result["statusCode"] == 200
        assert json.loads(result["body"]) == {"approvers": [{"id": "a"}]}
        assert execute.call_args.args[0].user_ids == [uid]

    def test_assign_validates_uuid_list(self):
        result = handler(_event("POST", f"/schedules/{_SCHEDULE}/approvers", {"user_ids": ["nope"]}), None)

        assert result["statusCode"] == 400

    def test_create_external_link_contract(self):
        link_id = uuid.uuid4()
        with patch(
            "src.application.usecases.external_link.create_external_link_usecase.CreateExternalLinkUseCase.execute",
            return_value=ExternalLinkCreated(link_id, "https://p", datetime(2026, 1, 8, tzinfo=UTC), "c@x.com", "C"),
        ) as execute:
            result = handler(
                _event("POST", f"/schedules/{_SCHEDULE}/external-links", {"client_email": "c@x.com", "client_name": "C"}),
                None,
            )

        assert result["statusCode"] == 200
        assert json.loads(result["body"]) == {
            "id": str(link_id),
            "portal_url": "https://p",
            "expires_at": "2026-01-08T00:00:00+00:00",
            "client_email": "c@x.com",
            "client_name": "C",
        }
        assert execute.call_args.args[0].expires_in_days == 7

    def test_revoke_external_link(self):
        link_id = str(uuid.uuid4())
        with patch(
            "src.application.usecases.external_link.revoke_external_link_usecase.RevokeExternalLinkUseCase.execute"
        ) as execute:
            result = handler(_event("DELETE", f"/schedules/{_SCHEDULE}/external-links/{link_id}"), None)

        assert result["statusCode"] == 200
        assert json.loads(result["body"]) == {"revoked": True}
        assert execute.call_args.args[0].link_id == link_id

    def test_decide_is_public_and_returns_status(self):
        with patch(
            "src.application.usecases.external_link.decide_external_link_usecase.DecideExternalLinkUseCase.execute",
            return_value=ExternalDecision(status="scheduled", decision="approve"),
        ) as execute:
            result = handler(
                _event(
                    "POST",
                    "/external/approval/tok/decide",
                    {"decision": "approve", "name": "Cli", "email": "cli@x.com"},
                    auth=False,
                ),
                None,
            )

        assert result["statusCode"] == 200
        assert json.loads(result["body"]) == {"status": "scheduled", "decision": "approve"}
        assert execute.call_args.args[0].token == "tok"

    def test_decide_validates_decision_literal(self):
        result = handler(
            _event("POST", "/external/approval/tok/decide", {"decision": "maybe", "name": "n", "email": "e@x.com"}, auth=False),
            None,
        )

        assert result["statusCode"] == 400

    def test_private_routes_require_auth(self):
        assert handler(_event("GET", f"/schedules/{_SCHEDULE}/approvers", auth=False), None)["statusCode"] == 401
