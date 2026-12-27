from __future__ import annotations

import uuid
from datetime import UTC, datetime
from unittest.mock import MagicMock, patch

import pytest

from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.errors.application.unprocessable import Unprocessable
from src.application.services.onboarding_workspace import resolve_onboarding_workspace
from src.application.usecases.onboarding.channel_usecases import (
    AdvanceStep4UseCase,
    BuildOnboardingConnectUrlUseCase,
    DisconnectChannelInput,
    DisconnectChannelUseCase,
    GetChannelsUseCase,
    OnboardingConnectUrlInput,
)
from src.application.usecases.onboarding.common import OnboardingActor
from src.application.usecases.onboarding.demo_usecases import (
    ApproveDemoContentUseCase,
    CompleteOnboardingUseCase,
    DemoContentActionInput,
    GenerateDemoUseCase,
    GetDemoContentUseCase,
    GetStep5StatusUseCase,
    RegenerateDemoContentUseCase,
    compute_brand_voice_score,
    profile_to_dict,
)
from src.application.usecases.onboarding.persona_usecases import (
    AdvanceStep3UseCase,
    CreatePersonaInput,
    CreatePersonaUseCase,
    DeletePersonaUseCase,
    ListPersonasUseCase,
    PersonaActionInput,
    UpdatePersonaInput,
    UpdatePersonaUseCase,
    parse_personas_response,
)
from src.application.usecases.onboarding.status_and_step1_usecases import (
    CreateLogoUploadUrlInput,
    CreateLogoUploadUrlUseCase,
    GetOnboardingStatusUseCase,
    SaveStep1Input,
    SaveStep1UseCase,
)
from src.application.usecases.onboarding.step2_usecases import (
    GetStep2UseCase,
    SaveStep2Input,
    SaveStep2UseCase,
)
from src.infra.gateways.jobs.base import WorkerKey

_STEP1 = "src.application.usecases.onboarding.status_and_step1_usecases"
_ACTOR = OnboardingActor(account_id=str(uuid.uuid4()), email="user@example.com")


def _make_uow():
    uow = MagicMock()
    uow.__enter__ = MagicMock(return_value=MagicMock())
    uow.__exit__ = MagicMock(return_value=False)
    return uow


def _workspace(step=0, **overrides):
    ws = MagicMock()
    ws.id = uuid.uuid4()
    ws.name = "Brand"
    ws.industry = "tech"
    ws.timezone = "America/Sao_Paulo"
    ws.onboarding_step = step
    ws.onboarding_completed_at = None
    ws.logo_url = None
    ws.site_url = None
    ws.instagram_url = None
    for key, value in overrides.items():
        setattr(ws, key, value)
    return ws


def _profile(**overrides):
    profile = MagicMock()
    profile.analysis_status = "pending"
    profile.voice_tones = None
    profile.color_palette = None
    profile.visual_style = None
    profile.approved_vocabulary = None
    profile.forbidden_terms = None
    profile.positioning = None
    profile.business_description = ""
    profile.products_services = ""
    profile.ai_generated_fields = None
    profile.anchor_image_url = None
    profile.anchor_description = None
    profile.anchor_status = "pending"
    profile.logo_status = "pending"
    for key, value in overrides.items():
        setattr(profile, key, value)
    return profile


def _repo(workspace=None, profile=None):
    repo = MagicMock()
    membership = MagicMock()
    membership.organization_id = uuid.uuid4()
    repo.first_membership.return_value = membership
    repo.latest_workspace.return_value = workspace
    repo.get_profile.return_value = profile
    repo.get_or_create_profile.return_value = profile
    return repo


class TestResolveOnboardingWorkspace:
    def test_uses_account_id_and_latest_workspace(self):
        ws = _workspace()
        repo = _repo(ws)

        assert resolve_onboarding_workspace(repo, _ACTOR.account_id, _ACTOR.email) is ws
        repo.find_user_id_by_email.assert_not_called()

    def test_falls_back_to_email_lookup(self):
        ws = _workspace()
        repo = _repo(ws)
        repo.find_user_id_by_email.return_value = uuid.uuid4()

        resolve_onboarding_workspace(repo, "not-a-uuid", "u@x.com")

        repo.find_user_id_by_email.assert_called_once_with("u@x.com")

    def test_unknown_user_is_404(self):
        repo = _repo()
        repo.find_user_id_by_email.return_value = None
        with pytest.raises(ResourceNotFound):
            resolve_onboarding_workspace(repo, None, "u@x.com")

    def test_no_membership_is_404(self):
        repo = _repo()
        repo.first_membership.return_value = None
        with pytest.raises(ResourceNotFound):
            resolve_onboarding_workspace(repo, _ACTOR.account_id, _ACTOR.email)

    def test_provisions_workspace_on_first_access(self):
        repo = _repo(None)
        repo.provision_workspace.return_value = _workspace()

        resolve_onboarding_workspace(repo, _ACTOR.account_id, "joana@acme.com")

        repo.provision_workspace.assert_called_once_with(repo.first_membership.return_value.organization_id, "joana")


class TestGetOnboardingStatusUseCase:
    def test_returns_status_with_pending_when_no_profile(self):
        ws = _workspace(step=2, logo_url="l", industry="food")

        result = GetOnboardingStatusUseCase(_repo(ws), _make_uow()).execute(_ACTOR)

        assert result["workspace_id"] == str(ws.id)
        assert (result["onboarding_step"], result["analysis_status"], result["onboarding_completed"]) == (2, "pending", False)
        assert (result["logo_url"], result["industry"]) == ("l", "food")

    def test_uses_profile_analysis_status(self):
        ws = _workspace(onboarding_completed_at=datetime.now(UTC))

        result = GetOnboardingStatusUseCase(_repo(ws, _profile(analysis_status="done")), _make_uow()).execute(_ACTOR)

        assert (result["analysis_status"], result["onboarding_completed"]) == ("done", True)


class TestSaveStep1UseCase:
    def _run(self, ws, profile, **fields):
        repo = _repo(ws, profile)
        dispatcher = MagicMock()
        base = dict(actor=_ACTOR, name="New", industry="retail", timezone="UTC")
        with patch("src.infra.gateways.jobs.factory.get_worker_dispatcher", return_value=dispatcher):
            result = SaveStep1UseCase(repo, _make_uow()).execute(SaveStep1Input(**{**base, **fields}))
        return result, repo, dispatcher

    def test_updates_workspace_and_marks_analysis_done_without_urls(self):
        ws, profile = _workspace(), _profile()

        result, repo, dispatcher = self._run(ws, profile)

        assert (ws.name, ws.industry, ws.timezone, ws.onboarding_step) == ("New", "retail", "UTC", 1)
        repo.get_or_create_profile.assert_called_once_with(ws.id, default_analysis_status="done")
        assert profile.analysis_status == "done"
        dispatcher.dispatch.assert_not_called()
        assert result == {"workspace_id": str(ws.id), "onboarding_step": 1, "analysis_queued": False}

    def test_queues_analysis_when_urls_present(self):
        ws, profile = _workspace(step=3), _profile()

        result, _, dispatcher = self._run(ws, profile, site_url="https://x.com", instagram_url="@x")

        assert ws.onboarding_step == 3
        assert result["analysis_queued"] is True
        key, payload = dispatcher.dispatch.call_args.args
        assert key == WorkerKey.analysis
        assert payload == {"workspace_id": str(ws.id), "site_url": "https://x.com", "instagram_url": "@x"}

    def test_does_not_redispatch_when_analysis_already_done(self):
        _, _, dispatcher = self._run(_workspace(), _profile(analysis_status="done"), site_url="https://x.com")

        dispatcher.dispatch.assert_not_called()

    def test_new_logo_dispatches_logo_describe(self):
        ws, profile = _workspace(logo_url="old"), _profile()

        _, _, dispatcher = self._run(ws, profile, logo_url="new")

        assert (ws.logo_url, profile.logo_status) == ("new", "processing")
        dispatcher.dispatch.assert_called_once_with(WorkerKey.logo_describe, {"workspace_id": str(ws.id), "logo_url": "new"})

    def test_same_logo_does_not_dispatch(self):
        _, _, dispatcher = self._run(_workspace(logo_url="same"), _profile(), logo_url="same")

        dispatcher.dispatch.assert_not_called()


class TestCreateLogoUploadUrlUseCase:
    def test_returns_presigned_and_public_urls(self):
        with (
            patch(f"{_STEP1}.LOGO_BUCKET", "bucket"),
            patch(f"{_STEP1}.AWS_REGION", "sa-east-1"),
            patch("src.infra.gateways.storage.s3_object_store.generate_presigned_put_url", return_value="https://put") as presign,
        ):
            result = CreateLogoUploadUrlUseCase().execute(CreateLogoUploadUrlInput("ws1", "image/png"))

        assert result["upload_url"] == "https://put"
        assert result["logo_url"].startswith("https://bucket.s3.sa-east-1.amazonaws.com/logos/ws1/")
        assert result["logo_url"].endswith(".png")
        bucket, key, content_type, expires = presign.call_args.args
        assert (bucket, content_type, expires) == ("bucket", "image/png", 300)
        assert key.startswith("logos/ws1/")

    def test_rejects_unsupported_content_type(self):
        with patch(f"{_STEP1}.LOGO_BUCKET", "bucket"), pytest.raises(Unprocessable):
            CreateLogoUploadUrlUseCase().execute(CreateLogoUploadUrlInput("ws1", "image/gif"))

    def test_rejects_when_bucket_missing(self):
        with patch(f"{_STEP1}.LOGO_BUCKET", ""), pytest.raises(Unprocessable):
            CreateLogoUploadUrlUseCase().execute(CreateLogoUploadUrlInput("ws1", "image/png"))


class TestStep2UseCases:
    def test_get_returns_pending_defaults_without_profile(self):
        ws = _workspace(logo_url="l")

        result = GetStep2UseCase(_repo(ws), _make_uow()).execute(_ACTOR)

        assert (result["analysis_status"], result["voice_tones"], result["logo_url"], result["anchor_status"]) == ("pending", None, "l", "pending")

    def test_get_returns_profile_data(self):
        profile = _profile(analysis_status="done", voice_tones=["fun"], business_description="", anchor_status="ready")

        result = GetStep2UseCase(_repo(_workspace(), profile), _make_uow()).execute(_ACTOR)

        assert (result["analysis_status"], result["voice_tones"], result["business_description"], result["anchor_status"]) == ("done", ["fun"], None, "ready")

    def test_save_updates_fields_caps_palette_and_advances(self):
        ws, profile = _workspace(step=1), _profile(ai_generated_fields={"positioning": True, "voice_tones": True})
        repo = _repo(ws, profile)

        result = SaveStep2UseCase(repo, _make_uow()).execute(
            SaveStep2Input(
                actor=_ACTOR,
                color_palette=[f"#{i}" for i in range(8)],
                positioning="pos",
                logo_url="logo",
                advance_to=3,
                edited_fields=["positioning", "unknown"],
            )
        )

        assert len(profile.color_palette) == 6
        assert (profile.positioning, ws.logo_url, ws.onboarding_step) == ("pos", "logo", 3)
        assert profile.ai_generated_fields == {"positioning": False, "voice_tones": True}
        assert result == {"workspace_id": str(ws.id), "onboarding_step": 3}

    def test_save_never_moves_step_backwards(self):
        ws = _workspace(step=5)

        SaveStep2UseCase(_repo(ws, _profile()), _make_uow()).execute(SaveStep2Input(actor=_ACTOR, advance_to=2))

        assert ws.onboarding_step == 5


def _persona(name="P", ai=False):
    persona = MagicMock()
    persona.id = uuid.uuid4()
    persona.workspace_id = uuid.uuid4()
    persona.name = name
    persona.description = ""
    persona.age_range = None
    persona.preferred_channels = []
    persona.pain_points = []
    persona.is_ai_generated = ai
    return persona


class TestParsePersonasResponse:
    def test_parses_fenced_json(self):
        assert parse_personas_response('```json\n{"personas": [{"name": "A"}]}\n```') == [{"name": "A"}]

    def test_returns_none_for_garbage_or_empty(self):
        assert parse_personas_response("nope") is None
        assert parse_personas_response('{"personas": []}') is None


class TestListPersonasUseCase:
    def test_returns_existing_without_seeding(self):
        repo = _repo(_workspace())
        repo.list_personas.return_value = [_persona("A")]
        with patch("src.infra.gateways.ai.factory.get_ai_provider") as provider:
            result = ListPersonasUseCase(repo, _make_uow()).execute(_ACTOR)

        provider.assert_not_called()
        assert [p["name"] for p in result["personas"]] == ["A"]

    def test_seeds_ai_suggestions_once(self):
        ws, profile = _workspace(), _profile(positioning="pos")
        repo = _repo(ws, profile)
        seeded = _persona("AI", ai=True)
        repo.list_personas.side_effect = [[], [seeded]]
        ai = MagicMock()
        ai.generate_content.return_value = '{"personas": [{"name": "AI", "description": "d"}, {"description": "no name"}]}'
        with patch("src.infra.gateways.ai.factory.get_ai_provider", return_value=ai):
            result = ListPersonasUseCase(repo, _make_uow()).execute(_ACTOR)

        assert repo.add_persona.call_count == 1
        added = repo.add_persona.call_args.args[0]
        assert (added.name, added.is_ai_generated, added.workspace_id) == ("AI", True, ws.id)
        assert profile.ai_generated_fields == {"personas_seeded": True}
        assert result["personas"][0]["is_ai_generated"] is True

    def test_does_not_reseed_after_user_deleted_suggestions(self):
        repo = _repo(_workspace(), _profile(positioning="pos", ai_generated_fields={"personas_seeded": True}))
        repo.list_personas.return_value = []
        with patch("src.infra.gateways.ai.factory.get_ai_provider") as provider:
            result = ListPersonasUseCase(repo, _make_uow()).execute(_ACTOR)

        provider.assert_not_called()
        assert result == {"personas": []}

    def test_ai_failure_is_swallowed(self):
        repo = _repo(_workspace(), _profile(positioning="pos"))
        repo.list_personas.return_value = []
        with patch("src.infra.gateways.ai.factory.get_ai_provider", side_effect=RuntimeError("down")):
            result = ListPersonasUseCase(repo, _make_uow()).execute(_ACTOR)

        assert result == {"personas": []}
        repo.add_persona.assert_not_called()


class TestPersonaMutations:
    def test_create_persona(self):
        ws = _workspace()
        repo = _repo(ws)
        repo.add_persona.side_effect = lambda p: p

        result = CreatePersonaUseCase(repo, _make_uow()).execute(CreatePersonaInput(actor=_ACTOR, name="Ana", pain_points=["x"]))

        assert (result["name"], result["is_ai_generated"], result["pain_points"], result["workspace_id"]) == ("Ana", False, ["x"], str(ws.id))

    def test_update_persona_marks_user_edited(self):
        persona = _persona("Old", ai=True)
        repo = _repo(_workspace())
        repo.find_persona.return_value = persona

        result = UpdatePersonaUseCase(repo, _make_uow()).execute(UpdatePersonaInput(actor=_ACTOR, persona_id=str(persona.id), name="New"))

        assert (persona.name, persona.is_ai_generated, result["name"]) == ("New", False, "New")

    def test_update_invalid_uuid_is_404(self):
        with pytest.raises(ResourceNotFound):
            UpdatePersonaUseCase(_repo(_workspace()), _make_uow()).execute(UpdatePersonaInput(actor=_ACTOR, persona_id="bad"))

    def test_delete_persona(self):
        persona = _persona()
        repo = _repo(_workspace())
        repo.find_persona.return_value = persona

        DeletePersonaUseCase(repo, _make_uow()).execute(PersonaActionInput(actor=_ACTOR, persona_id=str(persona.id)))

        repo.delete_persona.assert_called_once_with(persona)

    def test_delete_missing_is_404(self):
        repo = _repo(_workspace())
        repo.find_persona.return_value = None
        with pytest.raises(ResourceNotFound):
            DeletePersonaUseCase(repo, _make_uow()).execute(PersonaActionInput(actor=_ACTOR, persona_id=str(uuid.uuid4())))

    def test_advance_requires_persona(self):
        repo = _repo(_workspace())
        repo.list_personas.return_value = []
        with pytest.raises(Unprocessable):
            AdvanceStep3UseCase(repo, _make_uow()).execute(_ACTOR)

    def test_advance_moves_to_step_4(self):
        ws = _workspace(step=3)
        repo = _repo(ws)
        repo.list_personas.return_value = [_persona()]

        result = AdvanceStep3UseCase(repo, _make_uow()).execute(_ACTOR)

        assert result == {"workspace_id": str(ws.id), "onboarding_step": 4}


class TestChannelUseCases:
    def test_get_channels_lists_all_platforms(self):
        account = MagicMock(platform="instagram", username="@me", connected_at=datetime(2026, 1, 1, tzinfo=UTC))
        repo = _repo(_workspace())
        repo.list_social_accounts.return_value = [account]

        result = GetChannelsUseCase(repo, _make_uow()).execute(_ACTOR)

        by_platform = {c["platform"]: c for c in result["channels"]}
        assert set(by_platform) == {"instagram", "facebook", "linkedin", "x", "tiktok"}
        assert by_platform["instagram"] == {"platform": "instagram", "connected": True, "username": "@me", "connected_at": "2026-01-01T00:00:00+00:00"}
        assert by_platform["linkedin"]["connected"] is False

    def test_disconnect_missing_is_404(self):
        repo = _repo(_workspace())
        repo.disconnect_social_account.return_value = False
        with pytest.raises(ResourceNotFound):
            DisconnectChannelUseCase(repo, _make_uow()).execute(DisconnectChannelInput(actor=_ACTOR, platform="x"))

    def test_advance_step4(self):
        ws = _workspace(step=4)

        assert AdvanceStep4UseCase(_repo(ws), _make_uow()).execute(_ACTOR)["onboarding_step"] == 5

    def test_connect_url_delegates_to_integrations_flow(self):
        ws = _workspace()
        connect = MagicMock()
        connect.execute.return_value = "https://provider/auth"

        result = BuildOnboardingConnectUrlUseCase(_repo(ws), _make_uow(), connect).execute(
            OnboardingConnectUrlInput(actor=_ACTOR, platform="instagram")
        )

        sent = connect.execute.call_args.args[0]
        assert (sent.workspace_id, sent.platform, sent.account_id, sent.return_path) == (str(ws.id), "instagram", _ACTOR.account_id, "/onboarding?step=4")
        assert result == {"platform": "instagram", "authorization_url": "https://provider/auth"}


def _piece(content_type="feed", body="b", status="draft", version=1):
    piece = MagicMock()
    piece.id = uuid.uuid4()
    piece.content_type = content_type
    piece.body = body
    piece.status = status
    piece.version = version
    return piece


class TestDemoHelpers:
    def test_profile_to_dict_strips_and_defaults(self):
        assert profile_to_dict(None) == {}
        assert profile_to_dict(_profile(positioning=" p ", voice_tones=None)) == {
            "positioning": "p",
            "voice_tones": [],
            "visual_style": "",
            "approved_vocabulary": [],
            "forbidden_terms": [],
        }

    def test_brand_voice_score_capped_at_35(self):
        assert compute_brand_voice_score(None) == 0
        assert compute_brand_voice_score(_profile(voice_tones=["a"], positioning="p", visual_style="v")) == 35
        assert compute_brand_voice_score(_profile(voice_tones=["a"])) == 16


class TestDemoUseCases:
    def test_generate_locks_resets_and_creates_three_pieces(self):
        ws = _workspace()
        repo = _repo(ws, _profile())
        with patch("src.infra.services.demo_generator.generate_demo_content", return_value={"feed": "f", "story": "s", "copy": "c"}):
            result = GenerateDemoUseCase(repo, _make_uow()).execute(_ACTOR)

        repo.lock_workspace.assert_called_once_with(ws.id)
        repo.delete_demo_contents.assert_called_once_with(ws.id)
        assert [d.content_type for d in (c.args[0] for c in repo.add_demo_content.call_args_list)] == ["feed", "story", "copy"]
        assert result == {"workspace_id": str(ws.id), "generation_queued": True}

    def test_status_reflects_pieces(self):
        repo = _repo(_workspace(), _profile(positioning="p"))
        repo.list_demo_contents.return_value = [_piece(), _piece("story"), _piece("copy")]

        result = GetStep5StatusUseCase(repo, _make_uow()).execute(_ACTOR)

        assert result == {"generation_status": "done", "brand_voice_score": 16, "pieces_ready": True}

    def test_status_running_when_partial(self):
        repo = _repo(_workspace())
        repo.list_demo_contents.return_value = [_piece()]

        assert GetStep5StatusUseCase(repo, _make_uow()).execute(_ACTOR)["generation_status"] == "running"

    def test_get_content_serializes_pieces(self):
        piece = _piece(version=2)
        repo = _repo(_workspace())
        repo.list_demo_contents.return_value = [piece]

        result = GetDemoContentUseCase(repo, _make_uow()).execute(_ACTOR)

        assert result == {"pieces": [{"id": str(piece.id), "content_type": "feed", "body": "b", "status": "draft", "version": 2}]}

    def test_approve(self):
        piece = _piece()
        repo = _repo(_workspace())
        repo.find_demo_content.return_value = piece

        result = ApproveDemoContentUseCase(repo, _make_uow()).execute(DemoContentActionInput(actor=_ACTOR, content_id=str(piece.id)))

        assert (piece.status, result) == ("approved", {"id": str(piece.id), "status": "approved"})

    def test_approve_missing_is_404(self):
        repo = _repo(_workspace())
        repo.find_demo_content.return_value = None
        with pytest.raises(ResourceNotFound):
            ApproveDemoContentUseCase(repo, _make_uow()).execute(DemoContentActionInput(actor=_ACTOR, content_id=str(uuid.uuid4())))

    def test_regenerate_increments_version_and_replaces_body(self):
        piece = _piece("story", body="old", status="approved")
        repo = _repo(_workspace(), _profile())
        repo.find_demo_content.return_value = piece
        with patch("src.infra.services.demo_generator.generate_demo_content", return_value={"feed": "f", "story": "new", "copy": "c"}):
            result = RegenerateDemoContentUseCase(repo, _make_uow()).execute(DemoContentActionInput(actor=_ACTOR, content_id=str(piece.id)))

        assert (piece.body, piece.version, piece.status) == ("new", 2, "draft")
        assert result == {"id": str(piece.id), "version": 2, "status": "draft"}

    def _social_repo(self, accounts=None):
        repo = MagicMock()
        repo.list_active.return_value = accounts or []
        return repo

    def _connected_account(self, platform="instagram"):
        return MagicMock(platform=platform)

    def test_complete_first_time_dispatches_editorial_plan(self):
        ws = _workspace(step=5)
        dispatcher = MagicMock()
        billing_plan_repo = MagicMock()
        subscription_repo = MagicMock()
        subscription_repo.find_non_terminal_for_org.return_value = MagicMock()  # já tem assinatura, pula auto trial
        social_repo = self._social_repo([self._connected_account()])
        with patch("src.infra.gateways.jobs.factory.get_worker_dispatcher", return_value=dispatcher):
            result = CompleteOnboardingUseCase(
                _repo(ws), billing_plan_repo, subscription_repo, social_repo, _make_uow()
            ).execute(_ACTOR)

        assert ws.onboarding_step == 6
        assert ws.onboarding_completed_at is not None
        dispatcher.dispatch.assert_called_once_with(WorkerKey.editorial_plan, {"workspace_id": str(ws.id)})
        assert result == {"workspace_id": str(ws.id), "onboarding_step": 6}

    def test_complete_first_time_sends_connect_social_reminder_without_account(self):
        ws = _workspace(step=5)
        dispatcher = MagicMock()
        billing_plan_repo = MagicMock()
        subscription_repo = MagicMock()
        subscription_repo.find_non_terminal_for_org.return_value = MagicMock()
        social_repo = self._social_repo([])  # nenhuma conta conectada

        with (
            patch("src.infra.gateways.jobs.factory.get_worker_dispatcher", return_value=dispatcher),
            patch("src.infra.gateways.email.sender.send_connect_social_reminder") as mock_send,
        ):
            CompleteOnboardingUseCase(
                _repo(ws), billing_plan_repo, subscription_repo, social_repo, _make_uow()
            ).execute(_ACTOR)

        dispatcher.dispatch.assert_not_called()
        mock_send.assert_called_once()
        assert mock_send.call_args.kwargs["to_email"] == _ACTOR.email

    def test_complete_first_time_sends_reminder_when_only_non_publishable_platform_connected(self):
        ws = _workspace(step=5)
        dispatcher = MagicMock()
        billing_plan_repo = MagicMock()
        subscription_repo = MagicMock()
        subscription_repo.find_non_terminal_for_org.return_value = MagicMock()
        social_repo = self._social_repo([self._connected_account(platform="tiktok")])

        with (
            patch("src.infra.gateways.jobs.factory.get_worker_dispatcher", return_value=dispatcher),
            patch("src.infra.gateways.email.sender.send_connect_social_reminder") as mock_send,
        ):
            CompleteOnboardingUseCase(
                _repo(ws), billing_plan_repo, subscription_repo, social_repo, _make_uow()
            ).execute(_ACTOR)

        dispatcher.dispatch.assert_not_called()
        mock_send.assert_called_once()

    def test_complete_first_time_skips_reminder_without_email(self):
        ws = _workspace(step=5)
        dispatcher = MagicMock()
        billing_plan_repo = MagicMock()
        subscription_repo = MagicMock()
        subscription_repo.find_non_terminal_for_org.return_value = MagicMock()
        social_repo = self._social_repo([])
        actor_no_email = OnboardingActor(account_id=str(uuid.uuid4()), email=None)

        with (
            patch("src.infra.gateways.jobs.factory.get_worker_dispatcher", return_value=dispatcher),
            patch("src.infra.gateways.email.sender.send_connect_social_reminder") as mock_send,
        ):
            CompleteOnboardingUseCase(
                _repo(ws), billing_plan_repo, subscription_repo, social_repo, _make_uow()
            ).execute(actor_no_email)

        mock_send.assert_not_called()

    def test_complete_again_does_not_redispatch(self):
        done_at = datetime(2026, 1, 1, tzinfo=UTC)
        ws = _workspace(step=6, onboarding_completed_at=done_at)
        dispatcher = MagicMock()
        billing_plan_repo = MagicMock()
        subscription_repo = MagicMock()
        social_repo = self._social_repo()
        with patch("src.infra.gateways.jobs.factory.get_worker_dispatcher", return_value=dispatcher):
            CompleteOnboardingUseCase(
                _repo(ws), billing_plan_repo, subscription_repo, social_repo, _make_uow()
            ).execute(_ACTOR)

        assert ws.onboarding_completed_at == done_at
        dispatcher.dispatch.assert_not_called()
        subscription_repo.find_non_terminal_for_org.assert_not_called()
        social_repo.list_active.assert_not_called()

    def test_complete_first_time_starts_auto_trial_when_none_exists(self):
        ws = _workspace(step=5)
        dispatcher = MagicMock()
        billing_plan_repo = MagicMock()
        plan = MagicMock(id=uuid.uuid4())
        billing_plan_repo.find_by_lookup_key.return_value = plan
        subscription_repo = MagicMock()
        subscription_repo.find_non_terminal_for_org.return_value = None
        social_repo = self._social_repo([self._connected_account()])

        trial_end = datetime(2026, 2, 1, tzinfo=UTC)
        provider = MagicMock()
        provider.create_customer.return_value = "cus_123"
        provider.create_trial_subscription.return_value = MagicMock(
            external_subscription_id="sub_123",
            status="trialing",
            trial_end=trial_end,
            current_period_start=datetime(2026, 1, 18, tzinfo=UTC),
            current_period_end=trial_end,
        )

        with (
            patch("src.infra.gateways.jobs.factory.get_worker_dispatcher", return_value=dispatcher),
            patch("src.infra.gateways.payments.factory.get_payment_provider", return_value=provider),
        ):
            result = CompleteOnboardingUseCase(
                _repo(ws), billing_plan_repo, subscription_repo, social_repo, _make_uow()
            ).execute(_ACTOR)

        provider.create_trial_subscription.assert_called_once()
        assert result["trial"] == {"trial_end": "2026-02-01", "post_quota": 6}

    def test_complete_first_time_skips_auto_trial_without_email(self):
        ws = _workspace(step=5)
        dispatcher = MagicMock()
        billing_plan_repo = MagicMock()
        subscription_repo = MagicMock()
        subscription_repo.find_non_terminal_for_org.return_value = None
        social_repo = self._social_repo([self._connected_account()])
        actor_no_email = OnboardingActor(account_id=str(uuid.uuid4()), email=None)

        with patch("src.infra.gateways.jobs.factory.get_worker_dispatcher", return_value=dispatcher):
            result = CompleteOnboardingUseCase(
                _repo(ws), billing_plan_repo, subscription_repo, social_repo, _make_uow()
            ).execute(actor_no_email)

        billing_plan_repo.find_by_lookup_key.assert_not_called()
        assert "trial" not in result

    def test_complete_first_time_survives_stripe_failure(self):
        ws = _workspace(step=5)
        dispatcher = MagicMock()
        billing_plan_repo = MagicMock()
        billing_plan_repo.find_by_lookup_key.return_value = MagicMock(id=uuid.uuid4())
        subscription_repo = MagicMock()
        subscription_repo.find_non_terminal_for_org.return_value = None
        social_repo = self._social_repo([self._connected_account()])

        provider = MagicMock()
        provider.create_customer.side_effect = RuntimeError("stripe is down")

        with (
            patch("src.infra.gateways.jobs.factory.get_worker_dispatcher", return_value=dispatcher),
            patch("src.infra.gateways.payments.factory.get_payment_provider", return_value=provider),
        ):
            result = CompleteOnboardingUseCase(
                _repo(ws), billing_plan_repo, subscription_repo, social_repo, _make_uow()
            ).execute(_ACTOR)

        assert ws.onboarding_completed_at is not None
        assert "trial" not in result
