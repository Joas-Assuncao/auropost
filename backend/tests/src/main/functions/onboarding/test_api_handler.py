"""Integração do entrypoint src/main/functions/onboarding/api.py."""

from __future__ import annotations

import json
import uuid
from unittest.mock import MagicMock, patch

from sqlalchemy.orm import Session

from src.kernel.di.registry import Registry

Registry.get_instance().register_factory(Session, MagicMock)

with patch("src.infra.database.session.init_session_factory"):
    from src.main.functions.onboarding.api import handler

_USER = str(uuid.uuid4())
_PKG = "src.application.usecases.onboarding"


def _event(method: str, path: str, body: dict | None = None, auth: bool = True, query: dict | None = None) -> dict:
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
        "queryStringParameters": query,
    }


def _actor_of(execute):
    sent = execute.call_args.args[0]
    return getattr(sent, "actor", sent)


class TestOnboardingApi:
    def test_status_passes_actor_from_token(self):
        with patch(f"{_PKG}.status_and_step1_usecases.GetOnboardingStatusUseCase.execute", return_value={"onboarding_step": 1}) as execute:
            result = handler(_event("GET", "/onboarding/status"), None)

        assert result["statusCode"] == 200
        assert json.loads(result["body"]) == {"onboarding_step": 1}
        actor = _actor_of(execute)
        assert (actor.account_id, actor.email) == (_USER, "user@example.com")

    def test_requires_auth(self):
        assert handler(_event("GET", "/onboarding/status", auth=False), None)["statusCode"] == 401

    def test_step1_forwards_body(self):
        with patch(f"{_PKG}.status_and_step1_usecases.SaveStep1UseCase.execute", return_value={}) as execute:
            result = handler(_event("PUT", "/onboarding/step/1", {"name": "B", "industry": "tech", "timezone": "UTC", "site_url": "https://b.com"}), None)

        assert result["statusCode"] == 200
        sent = execute.call_args.args[0]
        assert (sent.name, sent.site_url, sent.logo_url) == ("B", "https://b.com", None)

    def test_step1_validates_required_fields(self):
        assert handler(_event("PUT", "/onboarding/step/1", {"name": "B"}), None)["statusCode"] == 400

    def test_logo_upload_url(self):
        with patch(f"{_PKG}.status_and_step1_usecases.CreateLogoUploadUrlUseCase.execute", return_value={"upload_url": "u", "logo_url": "l"}) as execute:
            result = handler(_event("POST", "/media/logo-upload-url", {"content_type": "image/png", "workspace_id": "w"}), None)

        assert json.loads(result["body"]) == {"upload_url": "u", "logo_url": "l"}
        sent = execute.call_args.args[0]
        assert (sent.workspace_id, sent.content_type) == ("w", "image/png")

    def test_step2_get_and_put(self):
        with (
            patch(f"{_PKG}.step2_usecases.GetStep2UseCase.execute", return_value={"analysis_status": "done"}),
            patch(f"{_PKG}.step2_usecases.SaveStep2UseCase.execute", return_value={"onboarding_step": 3}) as save,
        ):
            got = handler(_event("GET", "/onboarding/step/2"), None)
            put = handler(_event("PUT", "/onboarding/step/2", {"positioning": "p", "advance_to": 3, "edited_fields": ["positioning"]}), None)

        assert json.loads(got["body"]) == {"analysis_status": "done"}
        assert json.loads(put["body"]) == {"onboarding_step": 3}
        sent = save.call_args.args[0]
        assert (sent.positioning, sent.advance_to, sent.edited_fields, sent.voice_tones) == ("p", 3, ["positioning"], None)

    def test_personas_routes(self):
        pid = str(uuid.uuid4())
        with (
            patch(f"{_PKG}.persona_usecases.ListPersonasUseCase.execute", return_value={"personas": []}),
            patch(f"{_PKG}.persona_usecases.CreatePersonaUseCase.execute", return_value={"id": pid}) as create,
            patch(f"{_PKG}.persona_usecases.UpdatePersonaUseCase.execute", return_value={"id": pid}) as update,
            patch(f"{_PKG}.persona_usecases.DeletePersonaUseCase.execute", return_value=None) as delete,
            patch(f"{_PKG}.persona_usecases.AdvanceStep3UseCase.execute", return_value={"onboarding_step": 4}),
        ):
            listed = handler(_event("GET", "/onboarding/step/3/personas"), None)
            created = handler(_event("POST", "/onboarding/step/3/personas", {"name": "Ana"}), None)
            updated = handler(_event("PUT", f"/onboarding/step/3/personas/{pid}", {"name": "Bia"}), None)
            deleted = handler(_event("DELETE", f"/onboarding/step/3/personas/{pid}"), None)
            advanced = handler(_event("PUT", "/onboarding/step/3"), None)

        assert (listed["statusCode"], created["statusCode"], updated["statusCode"], deleted["statusCode"], advanced["statusCode"]) == (200, 201, 200, 204, 200)
        assert deleted["body"] == ""
        assert create.call_args.args[0].name == "Ana"
        assert (update.call_args.args[0].persona_id, update.call_args.args[0].name) == (pid, "Bia")
        assert delete.call_args.args[0].persona_id == pid

    def test_create_persona_requires_name(self):
        assert handler(_event("POST", "/onboarding/step/3/personas", {"description": "x"}), None)["statusCode"] == 400

    def test_channel_routes(self):
        with (
            patch(f"{_PKG}.channel_usecases.GetChannelsUseCase.execute", return_value={"channels": []}),
            patch(f"{_PKG}.channel_usecases.DisconnectChannelUseCase.execute", return_value=None) as disconnect,
            patch(f"{_PKG}.channel_usecases.AdvanceStep4UseCase.execute", return_value={"onboarding_step": 5}),
        ):
            channels = handler(_event("GET", "/onboarding/step/4/channels"), None)
            removed = handler(_event("DELETE", "/onboarding/step/4/channels/instagram"), None)
            advanced = handler(_event("PUT", "/onboarding/step/4"), None)

        assert (channels["statusCode"], removed["statusCode"], advanced["statusCode"]) == (200, 204, 200)
        assert disconnect.call_args.args[0].platform == "instagram"

    def test_social_connect_returns_authorization_url(self):
        with patch(
            f"{_PKG}.channel_usecases.BuildOnboardingConnectUrlUseCase.execute",
            return_value={"platform": "instagram", "authorization_url": "https://auth"},
        ) as execute:
            result = handler(_event("GET", "/social/instagram/connect"), None)

        assert json.loads(result["body"]) == {"platform": "instagram", "authorization_url": "https://auth"}
        assert execute.call_args.args[0].platform == "instagram"

    def test_social_callback_is_public_and_redirects(self):
        result = handler(_event("GET", "/social/instagram/callback", auth=False, query={"error": "denied"}), None)

        assert result["statusCode"] == 302
        assert "error=denied" in result["headers"]["Location"]

    def test_step5_routes(self):
        cid = str(uuid.uuid4())
        with (
            patch(f"{_PKG}.demo_usecases.GenerateDemoUseCase.execute", return_value={"generation_queued": True}),
            patch(f"{_PKG}.demo_usecases.GetStep5StatusUseCase.execute", return_value={"generation_status": "done"}),
            patch(f"{_PKG}.demo_usecases.GetDemoContentUseCase.execute", return_value={"pieces": []}),
            patch(f"{_PKG}.demo_usecases.ApproveDemoContentUseCase.execute", return_value={"id": cid, "status": "approved"}) as approve,
            patch(f"{_PKG}.demo_usecases.RegenerateDemoContentUseCase.execute", return_value={"id": cid, "version": 2}) as regenerate,
            patch(f"{_PKG}.demo_usecases.CompleteOnboardingUseCase.execute", return_value={"onboarding_step": 6}),
        ):
            responses = [
                handler(_event("POST", "/onboarding/step/5/generate"), None),
                handler(_event("GET", "/onboarding/step/5/status"), None),
                handler(_event("GET", "/onboarding/step/5/content"), None),
                handler(_event("PUT", f"/onboarding/step/5/content/{cid}/approve"), None),
                handler(_event("POST", f"/onboarding/step/5/content/{cid}/regenerate"), None),
                handler(_event("PUT", "/onboarding/step/5/complete"), None),
            ]

        assert [r["statusCode"] for r in responses] == [200] * 6
        assert json.loads(responses[5]["body"]) == {"onboarding_step": 6}
        assert approve.call_args.args[0].content_id == cid
        assert regenerate.call_args.args[0].content_id == cid

    def test_usecase_404_maps_to_response(self):
        from src.application.errors.application.resource_not_found import (
            ResourceNotFound,
        )

        with patch(f"{_PKG}.status_and_step1_usecases.GetOnboardingStatusUseCase.execute", side_effect=ResourceNotFound("No workspace found for this user")):
            result = handler(_event("GET", "/onboarding/status"), None)

        assert result["statusCode"] == 404
        assert json.loads(result["body"])["message"] == "No workspace found for this user"

    def test_unknown_route_is_404(self):
        assert handler(_event("GET", "/onboarding/nope"), None)["statusCode"] == 404
