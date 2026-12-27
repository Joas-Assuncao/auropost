"""Integração do entrypoint src/main/functions/schedule/api.py."""

from __future__ import annotations

import json
import uuid
from unittest.mock import MagicMock, patch

from sqlalchemy.orm import Session

from src.kernel.di.registry import Registry

Registry.get_instance().register_factory(Session, MagicMock)

with patch("src.infra.database.session.init_session_factory"):
    from src.main.functions.schedule.api import handler

_USER = str(uuid.uuid4())
_WS = str(uuid.uuid4())
_SCHED = str(uuid.uuid4())
_PKG = "src.application.usecases.schedule"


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


class TestScheduleApi:
    def test_create_returns_201(self):
        with patch(f"{_PKG}.create_schedule_usecase.CreateScheduleUseCase.execute", return_value={"id": "p"}) as execute:
            result = handler(
                _event(
                    "POST",
                    f"/workspaces/{_WS}/schedules",
                    {"content_id": str(uuid.uuid4()), "platform": "instagram", "scheduled_at": "2026-03-01T12:00:00Z"},
                ),
                None,
            )

        assert result["statusCode"] == 201
        assert json.loads(result["body"]) == {"id": "p"}
        sent = execute.call_args.args[0]
        assert (sent.workspace_id, sent.platform) == (_WS, "instagram")
        assert sent.scheduled_at.year == 2026

    def test_create_validates_payload(self):
        result = handler(_event("POST", f"/workspaces/{_WS}/schedules", {"platform": "instagram"}), None)

        assert result["statusCode"] == 400

    def test_list_wraps_items(self):
        with patch(f"{_PKG}.read_schedule_usecases.ListSchedulesUseCase.execute", return_value=[{"id": "1"}]):
            result = handler(_event("GET", f"/workspaces/{_WS}/schedules"), None)

        assert json.loads(result["body"]) == {"items": [{"id": "1"}]}

    def test_get_returns_payload(self):
        with patch(f"{_PKG}.read_schedule_usecases.GetScheduleUseCase.execute", return_value={"id": _SCHED}) as execute:
            result = handler(_event("GET", f"/schedules/{_SCHED}"), None)

        assert result["statusCode"] == 200
        assert execute.call_args.args[0].schedule_id == _SCHED

    def test_update_forwards_fields(self):
        with patch(f"{_PKG}.mutate_schedule_usecases.UpdateScheduleUseCase.execute", return_value={}) as execute:
            result = handler(_event("PATCH", f"/schedules/{_SCHED}", {"platform": "linkedin"}), None)

        assert result["statusCode"] == 200
        sent = execute.call_args.args[0]
        assert (sent.platform, sent.scheduled_at) == ("linkedin", None)

    def test_approve_and_reject_pass_decision(self):
        with patch(f"{_PKG}.mutate_schedule_usecases.DecideScheduleUseCase.execute", return_value={}) as execute:
            handler(_event("POST", f"/schedules/{_SCHED}/approve"), None)
            handler(_event("POST", f"/schedules/{_SCHED}/reject"), None)

        decisions = [c.args[0].decision for c in execute.call_args_list]
        assert decisions == ["approved", "rejected"]

    def test_delete_cancels(self):
        with patch(f"{_PKG}.mutate_schedule_usecases.CancelScheduleUseCase.execute", return_value={"status": "canceled"}):
            result = handler(_event("DELETE", f"/schedules/{_SCHED}"), None)

        assert json.loads(result["body"]) == {"status": "canceled"}

    def test_reactivate_route(self):
        with patch(f"{_PKG}.mutate_schedule_usecases.ReactivateScheduleUseCase.execute", return_value={"status": "scheduled"}):
            result = handler(_event("POST", f"/schedules/{_SCHED}/reactivate"), None)

        assert json.loads(result["body"]) == {"status": "scheduled"}

    def test_routes_require_auth(self):
        assert handler(_event("GET", f"/workspaces/{_WS}/schedules", auth=False), None)["statusCode"] == 401
