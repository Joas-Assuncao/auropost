from __future__ import annotations

import json
import uuid
from datetime import UTC, date, datetime
from unittest.mock import MagicMock, patch

from src.application.workers.editorial_plan_worker import EditorialPlanWorkerHandler
from src.infra.database.models.legacy.editorial import EditorialPlan

_MODULE = "src.application.workers.editorial_plan_worker"


def _make_workspace(workspace_id=None, deleted_at=None, industry="tech"):
    ws = MagicMock()
    ws.id = workspace_id or uuid.uuid4()
    ws.deleted_at = deleted_at
    ws.industry = industry
    ws.organization_id = uuid.uuid4()
    ws.name = "Test Workspace"
    ws.onboarding_completed_at = datetime.now(UTC)
    return ws


def _make_profile():
    p = MagicMock()
    p.business_description = "A great business"
    p.products_services = "Products A, B"
    p.positioning = "Premium"
    p.voice_tones = ["professional"]
    p.visual_style = "clean"
    p.approved_vocabulary = []
    p.forbidden_terms = []
    p.visual_identity = ""
    return p


def _make_period(start=None, end=None, quota=10, is_trial=False):
    p = MagicMock()
    p.start = start or date(2026, 8, 1)
    p.end = end or date(2026, 8, 31)
    p.quota = quota
    p.is_trial = is_trial
    return p


def _llm_response(items=None):
    if items is None:
        items = [
            {
                "planned_date": "2026-08-05",
                "concept": "Post concept",
                "caption": "Caption text",
                "rationale": "Why this",
                "visual_format": "editorial_photo",
                "creative_brief": "Brief",
            }
        ]
    return json.dumps({"items": items, "title": "Plan August", "summary": "Summary"})


def _scope(session):
    ctx = MagicMock()
    ctx.__enter__ = MagicMock(return_value=session)
    ctx.__exit__ = MagicMock(return_value=False)
    return ctx


def _build_session(
    workspace,
    profile,
    period,
    has_social=True,
    has_active_plan=False,
    workspace_count=1,
    comm_dates=None,
    llm_niche_count=1,
):
    session = MagicMock()
    session.add = MagicMock()
    session.flush = MagicMock()

    plan = MagicMock()
    plan.id = uuid.uuid4()
    plan.status = "generating"

    content_obj = MagicMock()
    content_obj.id = uuid.uuid4()
    system_user = MagicMock()
    system_user.id = uuid.uuid4()

    def _query(model):
        q = MagicMock()
        name = getattr(model, "__name__", "")

        if name == "Workspace":
            ws_q = MagicMock()
            ws_q.filter.return_value.first.return_value = workspace
            ws_q.filter.return_value.count.return_value = workspace_count
            return ws_q
        if name == "OnboardingProfile":
            q.filter.return_value.first.return_value = profile
        if name == "SocialAccount":
            q.filter.return_value.count.return_value = 1 if has_social else 0
        if name == "EditorialPlan":
            plan_q = MagicMock()
            plan_q.filter.return_value.count.return_value = 1 if has_active_plan else 0
            plan_q.filter.return_value.first.return_value = plan
            return plan_q
        if name == "CommemorativeDate":
            q.filter.return_value.count.return_value = llm_niche_count
            q.filter.return_value.all.return_value = comm_dates or []
        if name == "User":
            q.filter.return_value.first.return_value = system_user
        return q

    session.query.side_effect = _query
    return session, plan


class TestEditorialPlanWorkerHandler:
    def test_handler_skips_deleted_workspace(self):
        workspace_id = uuid.uuid4()
        deleted_ws = _make_workspace(workspace_id=workspace_id, deleted_at=datetime.now(UTC))
        session, plan = _build_session(deleted_ws, _make_profile(), _make_period())

        with patch(f"{_MODULE}.session_scope", return_value=_scope(session)):
            EditorialPlanWorkerHandler().handle({"workspace_id": str(workspace_id)})

        plan.status == "generating"  # status not changed, just returned early

    def test_handler_skips_when_no_social_account(self):
        workspace_id = uuid.uuid4()
        ws = _make_workspace(workspace_id=workspace_id)
        session, plan = _build_session(ws, _make_profile(), _make_period(), has_social=False)

        with (
            patch(f"{_MODULE}.session_scope", return_value=_scope(session)),
            patch(f"{_MODULE}.resolve_period", return_value=_make_period()),
        ):
            EditorialPlanWorkerHandler().handle({"workspace_id": str(workspace_id)})

    def test_handler_skips_when_active_plan_exists(self):
        workspace_id = uuid.uuid4()
        ws = _make_workspace(workspace_id=workspace_id)
        session, plan = _build_session(ws, _make_profile(), _make_period(), has_active_plan=True)

        with (
            patch(f"{_MODULE}.session_scope", return_value=_scope(session)),
            patch(f"{_MODULE}.resolve_period", return_value=_make_period()),
        ):
            EditorialPlanWorkerHandler().handle({"workspace_id": str(workspace_id)})

    def test_handler_creates_plan_items_on_success(self):
        workspace_id = uuid.uuid4()
        ws = _make_workspace(workspace_id=workspace_id)
        profile = _make_profile()
        period = _make_period()
        session, _ = _build_session(ws, profile, period)

        added_objects = []
        session.add.side_effect = added_objects.append

        mock_provider = MagicMock()
        mock_provider.generate_content.return_value = _llm_response()

        with (
            patch(f"{_MODULE}.session_scope", return_value=_scope(session)),
            patch(f"{_MODULE}.resolve_period", return_value=period),
            patch(f"{_MODULE}.get_usage", return_value=0),
            patch(f"{_MODULE}.get_ai_provider", return_value=mock_provider),
            patch.object(EditorialPlanWorkerHandler, "_notify_plan_ready"),
            patch(f"{_MODULE}._enrich_niche_dates_with_llm"),
        ):
            EditorialPlanWorkerHandler().handle({"workspace_id": str(workspace_id)})

        plans = [o for o in added_objects if isinstance(o, EditorialPlan)]
        assert len(plans) == 1
        assert plans[0].status == "ready"
        assert plans[0].title == "Plan August"
        assert plans[0].is_trial is False

    def test_handler_marks_plan_as_trial_when_period_is_trial(self):
        workspace_id = uuid.uuid4()
        ws = _make_workspace(workspace_id=workspace_id)
        profile = _make_profile()
        period = _make_period(is_trial=True, quota=6)
        session, _ = _build_session(ws, profile, period)

        added_objects = []
        session.add.side_effect = added_objects.append

        mock_provider = MagicMock()
        mock_provider.generate_content.return_value = _llm_response()

        with (
            patch(f"{_MODULE}.session_scope", return_value=_scope(session)),
            patch(f"{_MODULE}.resolve_period", return_value=period),
            patch(f"{_MODULE}.get_usage", return_value=0),
            patch(f"{_MODULE}.get_ai_provider", return_value=mock_provider),
            patch.object(EditorialPlanWorkerHandler, "_notify_plan_ready"),
            patch(f"{_MODULE}._enrich_niche_dates_with_llm"),
        ):
            EditorialPlanWorkerHandler().handle({"workspace_id": str(workspace_id)})

        plans = [o for o in added_objects if isinstance(o, EditorialPlan)]
        assert plans[0].is_trial is True

    def test_handler_marks_plan_failed_on_llm_error(self):
        workspace_id = uuid.uuid4()
        ws = _make_workspace(workspace_id=workspace_id)
        profile = _make_profile()
        period = _make_period()
        session, plan = _build_session(ws, profile, period)

        mock_provider = MagicMock()
        mock_provider.generate_content.side_effect = RuntimeError("LLM timeout")

        with (
            patch(f"{_MODULE}.session_scope", return_value=_scope(session)),
            patch(f"{_MODULE}.resolve_period", return_value=period),
            patch(f"{_MODULE}.get_usage", return_value=0),
            patch(f"{_MODULE}.get_ai_provider", return_value=mock_provider),
            patch(f"{_MODULE}._enrich_niche_dates_with_llm"),
        ):
            EditorialPlanWorkerHandler().handle({"workspace_id": str(workspace_id)})

        assert plan.status == "failed"

    def test_handler_marks_plan_failed_when_llm_returns_no_items(self):
        workspace_id = uuid.uuid4()
        ws = _make_workspace(workspace_id=workspace_id)
        profile = _make_profile()
        period = _make_period()
        session, _ = _build_session(ws, profile, period)

        added_objects = []
        session.add.side_effect = added_objects.append

        mock_provider = MagicMock()
        mock_provider.generate_content.return_value = _llm_response(items=[])

        with (
            patch(f"{_MODULE}.session_scope", return_value=_scope(session)),
            patch(f"{_MODULE}.resolve_period", return_value=period),
            patch(f"{_MODULE}.get_usage", return_value=0),
            patch(f"{_MODULE}.get_ai_provider", return_value=mock_provider),
            patch.object(EditorialPlanWorkerHandler, "_notify_plan_ready"),
            patch(f"{_MODULE}._enrich_niche_dates_with_llm"),
        ):
            EditorialPlanWorkerHandler().handle({"workspace_id": str(workspace_id)})

        plans = [o for o in added_objects if isinstance(o, EditorialPlan)]
        assert len(plans) == 1
        assert plans[0].status == "failed"


class TestNotifyPlanReady:
    def test_sends_email_with_plan_url_without_plan_id_and_trial_flag(self):
        workspace_id = uuid.uuid4()
        plan_id = uuid.uuid4()

        plan = MagicMock(is_trial=True, planned_count=6)
        workspace = MagicMock(name="Acme")
        workspace.name = "Acme"
        workspace.organization_id = uuid.uuid4()

        member = MagicMock(user_id=uuid.uuid4())
        user = MagicMock(email="owner@acme.com")

        session = MagicMock()

        def _query(model):
            q = MagicMock()
            name = getattr(model, "__name__", "")
            if name == "EditorialPlan":
                q.filter.return_value.first.return_value = plan
            elif name == "Workspace":
                q.filter.return_value.first.return_value = workspace
            elif name == "OrganizationUser":
                q.filter.return_value.all.return_value = [member]
            elif name == "User":
                q.filter.return_value.first.return_value = user
            return q

        session.query.side_effect = _query

        with (
            patch(f"{_MODULE}.session_scope", return_value=_scope(session)),
            patch(f"{_MODULE}.send_plan_ready") as mock_send,
            patch.dict("os.environ", {"FRONTEND_URL": "https://app.auropost.com"}),
        ):
            EditorialPlanWorkerHandler()._notify_plan_ready(str(workspace_id), str(plan_id))

        mock_send.assert_called_once_with(
            to_email="owner@acme.com",
            workspace_name="Acme",
            plan_url=f"https://app.auropost.com/workspaces/{workspace_id}/planning",
            is_trial=True,
            planned_count=6,
        )


class TestParsePlanResponse:
    def test_parses_valid_json_object(self):
        from src.application.workers.editorial_plan_worker import _parse_plan_response

        raw = json.dumps({"items": [{"planned_date": "2026-08-01"}], "title": "Plan"})
        result = _parse_plan_response(raw)
        assert result is not None
        assert "items" in result

    def test_parses_json_wrapped_in_markdown_fences(self):
        from src.application.workers.editorial_plan_worker import _parse_plan_response

        raw = "```json\n" + json.dumps({"items": []}) + "\n```"
        result = _parse_plan_response(raw)
        assert result is not None

    def test_parses_bare_json_array(self):
        from src.application.workers.editorial_plan_worker import _parse_plan_response

        raw = json.dumps([{"planned_date": "2026-08-01", "concept": "X"}])
        result = _parse_plan_response(raw)
        assert result is not None
        assert "items" in result

    def test_returns_none_for_invalid_json(self):
        from src.application.workers.editorial_plan_worker import _parse_plan_response

        result = _parse_plan_response("not json at all {{")
        assert result is None
