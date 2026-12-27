"""Integração do entrypoint src/main/functions/organization/api.py (rotas + contratos HTTP)."""

from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime
from unittest.mock import MagicMock, patch

from sqlalchemy.orm import Session

from src.kernel.di.registry import Registry

Registry.get_instance().register_factory(Session, MagicMock)

with patch("src.infra.database.session.init_session_factory"):
    from src.main.functions.organization.api import handler

_ORG = str(uuid.uuid4())
_USER = str(uuid.uuid4())


def _event(method: str, path: str, body: dict | None = None, auth: bool = True) -> dict:
    return {
        "requestContext": {
            "http": {"method": method, "path": path},
            "authorizer": {"jwt": {"claims": {"custom:db_user_id": _USER, "email": "u@x.com"}}} if auth else {},
        },
        "rawPath": path,
        "headers": {"content-type": "application/json"},
        "body": json.dumps(body) if body else None,
        "cookies": [],
        "pathParameters": None,
        "queryStringParameters": None,
    }


class TestOrganizationApi:
    def test_send_invite_returns_201_with_contract(self):
        from src.application.usecases.organization.send_invite_usecase import (
            SendInviteResult,
        )

        result_obj = SendInviteResult(
            id=uuid.uuid4(), email="a@b.com", role="manager", expires_at=datetime(2026, 1, 8, tzinfo=UTC)
        )
        with patch(
            "src.application.usecases.organization.send_invite_usecase.SendInviteUseCase.execute",
            return_value=result_obj,
        ) as execute:
            result = handler(_event("POST", f"/organizations/{_ORG}/invites", {"email": "a@b.com"}), None)

        assert result["statusCode"] == 201
        assert json.loads(result["body"]) == {
            "id": str(result_obj.id),
            "email": "a@b.com",
            "role": "manager",
            "expires_at": "2026-01-08T00:00:00+00:00",
        }
        sent = execute.call_args.args[0]
        assert (sent.org_id, sent.email, sent.account_id) == (_ORG, "a@b.com", _USER)

    def test_send_invite_validates_email(self):
        result = handler(_event("POST", f"/organizations/{_ORG}/invites", {"email": "not-an-email"}), None)

        assert result["statusCode"] == 400
        assert json.loads(result["body"])["code"] == "VALIDATION"

    def test_list_invites_wraps_in_invites_key(self):
        with patch(
            "src.application.usecases.organization.list_invites_usecase.ListInvitesUseCase.execute",
            return_value=[{"id": "1"}],
        ):
            result = handler(_event("GET", f"/organizations/{_ORG}/invites"), None)

        assert result["statusCode"] == 200
        assert json.loads(result["body"]) == {"invites": [{"id": "1"}]}

    def test_revoke_invite_returns_ok(self):
        invite_id = str(uuid.uuid4())
        with patch(
            "src.application.usecases.organization.revoke_invite_usecase.RevokeInviteUseCase.execute"
        ) as execute:
            result = handler(_event("DELETE", f"/organizations/{_ORG}/invites/{invite_id}"), None)

        assert result["statusCode"] == 200
        assert json.loads(result["body"]) == {"ok": True}
        assert execute.call_args.args[0].invite_id == invite_id

    def test_preview_invite_is_public(self):
        with patch(
            "src.application.usecases.organization.preview_invite_usecase.PreviewInviteUseCase.execute",
            return_value={"status": "pending"},
        ) as execute:
            result = handler(_event("GET", "/invites/tok-123", auth=False), None)

        assert result["statusCode"] == 200
        assert execute.call_args.args[0].token == "tok-123"

    def test_accept_invite_requires_auth(self):
        result = handler(_event("POST", "/invites/tok/accept", auth=False), None)

        assert result["statusCode"] == 401

    def test_accept_invite_returns_org_and_role(self):
        from src.application.usecases.organization.accept_invite_usecase import (
            AcceptInviteResult,
        )

        org_id = uuid.uuid4()
        with patch(
            "src.application.usecases.organization.accept_invite_usecase.AcceptInviteUseCase.execute",
            return_value=AcceptInviteResult(organization_id=org_id, role="manager"),
        ):
            result = handler(_event("POST", "/invites/tok/accept"), None)

        assert result["statusCode"] == 200
        assert json.loads(result["body"]) == {"organization_id": str(org_id), "role": "manager"}

    def test_unknown_route_returns_404(self):
        result = handler(_event("GET", "/organizations/nope/other"), None)

        assert result["statusCode"] == 404
