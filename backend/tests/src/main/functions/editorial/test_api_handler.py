"""Integração do entrypoint src/main/functions/editorial/api.py."""

from __future__ import annotations

import json
import uuid
from unittest.mock import MagicMock, patch

from sqlalchemy.orm import Session

from src.kernel.di.registry import Registry

Registry.get_instance().register_factory(Session, MagicMock)

with patch("src.infra.database.session.init_session_factory"):
    from src.main.functions.editorial.api import handler

_USER = str(uuid.uuid4())
_WS = str(uuid.uuid4())
_PLAN = str(uuid.uuid4())
_ITEM = str(uuid.uuid4())
_PKG = "src.application.usecases.editorial"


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


class TestEditorialApi:
    def test_list_plans_forwards_workspace_id(self):
        with patch(f"{_PKG}.list_and_detail_usecases.ListPlansUseCase.execute", return_value={"plans": []}) as execute:
            result = handler(_event("GET", f"/workspaces/{_WS}/editorial-plans"), None)

        assert result["statusCode"] == 200
        assert json.loads(result["body"]) == {"plans": []}
        sent = execute.call_args.args[0]
        assert (sent.workspace_id, sent.account_id) == (_WS, _USER)

    def test_unseen_plan_route_does_not_match_list_route(self):
        with patch(f"{_PKG}.list_and_detail_usecases.UnseenPlanUseCase.execute", return_value={"unseen": False, "plan": None}) as execute:
            result = handler(_event("GET", f"/workspaces/{_WS}/editorial-plans/unseen"), None)

        assert result["statusCode"] == 200
        execute.assert_called_once()

    def test_get_plan_forwards_plan_id(self):
        with patch(f"{_PKG}.list_and_detail_usecases.GetPlanUseCase.execute", return_value={"id": _PLAN}) as execute:
            result = handler(_event("GET", f"/editorial-plans/{_PLAN}"), None)

        assert result["statusCode"] == 200
        assert execute.call_args.args[0].plan_id == _PLAN

    def test_mark_seen_forwards_plan_id(self):
        with patch(f"{_PKG}.list_and_detail_usecases.MarkSeenUseCase.execute", return_value={"ok": True}) as execute:
            result = handler(_event("POST", f"/editorial-plans/{_PLAN}/mark-seen"), None)

        assert result["statusCode"] == 200
        assert execute.call_args.args[0].plan_id == _PLAN

    def test_approve_item_forwards_item_id(self):
        with patch(f"{_PKG}.item_usecases.ApproveItemUseCase.execute", return_value={"ok": True}) as execute:
            result = handler(_event("POST", f"/editorial-plan-items/{_ITEM}/approve"), None)

        assert result["statusCode"] == 200
        assert execute.call_args.args[0].item_id == _ITEM

    def test_reject_item_forwards_body(self):
        with patch(f"{_PKG}.item_usecases.RejectItemUseCase.execute", return_value={"ok": True}) as execute:
            result = handler(
                _event(
                    "POST",
                    f"/editorial-plan-items/{_ITEM}/reject",
                    {"rejected_parts": ["concept"], "revision_note": "note"},
                ),
                None,
            )

        assert result["statusCode"] == 200
        sent = execute.call_args.args[0]
        assert (sent.item_id, sent.rejected_parts, sent.revision_note) == (_ITEM, ["concept"], "note")

    def test_replan_forwards_plan_id_and_feedback(self):
        with patch(f"{_PKG}.replan_usecase.ReplanWithFeedbackUseCase.execute", return_value={"ok": True, "replanned_count": 2}) as execute:
            result = handler(
                _event("POST", f"/editorial-plans/{_PLAN}/replan", {"feedback": "Quero um tom mais divertido"}),
                None,
            )

        assert result["statusCode"] == 200
        sent = execute.call_args.args[0]
        assert (sent.plan_id, sent.feedback) == (_PLAN, "Quero um tom mais divertido")

    def test_requires_auth(self):
        assert handler(_event("GET", f"/workspaces/{_WS}/editorial-plans", auth=False), None)["statusCode"] == 401
