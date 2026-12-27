from __future__ import annotations

import json
import uuid
from datetime import UTC, date, datetime
from unittest.mock import MagicMock, patch

import pytest

from src.application.errors.application.coded_error import CodedError
from src.application.errors.application.conflict import Conflict
from src.application.errors.application.forbidden import Forbidden
from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.errors.application.unprocessable import Unprocessable
from src.application.services.content.generation import GenerationContext
from src.application.usecases.editorial.item_usecases import (
    ApproveItemInput,
    ApproveItemUseCase,
    RejectItemInput,
    RejectItemUseCase,
)
from src.application.usecases.editorial.list_and_detail_usecases import (
    GetPlanInput,
    GetPlanUseCase,
    ListPlansInput,
    ListPlansUseCase,
    MarkSeenInput,
    MarkSeenUseCase,
    UnseenPlanInput,
    UnseenPlanUseCase,
)
from src.application.usecases.editorial.replan_usecase import (
    ReplanWithFeedbackInput,
    ReplanWithFeedbackUseCase,
)
from src.infra.database.models.legacy.content import ContentStatus, ContentType

_LIST = "src.application.usecases.editorial.list_and_detail_usecases"
_ITEM = "src.application.usecases.editorial.item_usecases"
_REPLAN = "src.application.usecases.editorial.replan_usecase"
_ACCOUNT = str(uuid.uuid4())


def _make_uow():
    uow = MagicMock()
    uow.__enter__ = MagicMock(return_value=MagicMock())
    uow.__exit__ = MagicMock(return_value=False)
    return uow


def _repo(session=None):
    repo = MagicMock()
    repo.session = session or MagicMock()
    return repo


def _plan(workspace_id=None, status="ready", seen_at=None):
    plan = MagicMock()
    plan.id = uuid.uuid4()
    plan.workspace_id = workspace_id or uuid.uuid4()
    plan.period_start = date(2026, 6, 1)
    plan.period_end = date(2026, 6, 30)
    plan.status = status
    plan.title = "Junho"
    plan.summary = "Resumo"
    plan.planned_count = 3
    plan.seen_at = seen_at
    plan.created_at = datetime(2026, 6, 1, tzinfo=UTC)
    return plan


def _workspace(workspace_id=None):
    workspace = MagicMock()
    workspace.id = workspace_id or uuid.uuid4()
    workspace.organization_id = uuid.uuid4()
    workspace.industry = "coffee"
    workspace.logo_url = None
    return workspace


def _item(content, status="pending"):
    item = MagicMock()
    item.id = uuid.uuid4()
    item.approval_status = status
    item.content = content
    item.planned_date = date(2026, 6, 1)
    item.position = 0
    item.rationale = None
    item.rejected_parts = None
    item.revision_note = None
    item.revision_count = 0
    item.briefing_revision_count = 0
    item.commemorative_date = None
    return item


def _content():
    content = MagicMock()
    content.id = uuid.uuid4()
    content.creative_brief = "A cup of coffee on a wooden table"
    content.visual_format = "editorial_photo"
    content.content_type = ContentType.single
    content.images = []
    return content


class TestListPlansUseCase:
    def test_returns_active_plans_for_authorized_workspace(self):
        workspace_id = uuid.uuid4()
        plan = _plan(workspace_id=workspace_id)
        repo = _repo()
        repo.list_active_plans.return_value = [plan]

        with patch(f"{_LIST}.assert_workspace_access"):
            result = ListPlansUseCase(repo, _make_uow()).execute(
                ListPlansInput(workspace_id=str(workspace_id), account_id=_ACCOUNT)
            )

        assert result["plans"][0]["id"] == str(plan.id)
        assert result["plans"][0]["status"] == "ready"
        repo.list_active_plans.assert_called_once_with(workspace_id)

    def test_propagates_forbidden_from_workspace_access(self):
        repo = _repo()

        with patch(f"{_LIST}.assert_workspace_access", side_effect=Forbidden("access denied")), \
             pytest.raises(Forbidden):
            ListPlansUseCase(repo, _make_uow()).execute(
                ListPlansInput(workspace_id=str(uuid.uuid4()), account_id=_ACCOUNT)
            )


class TestUnseenPlanUseCase:
    def test_returns_unseen_false_when_no_plan(self):
        repo = _repo()
        repo.find_unseen_ready_plan.return_value = None

        with patch(f"{_LIST}.assert_workspace_access"):
            result = UnseenPlanUseCase(repo, _make_uow()).execute(
                UnseenPlanInput(workspace_id=str(uuid.uuid4()), account_id=_ACCOUNT)
            )

        assert result == {"unseen": False, "plan": None}

    def test_returns_unseen_plan_summary(self):
        plan = _plan()
        repo = _repo()
        repo.find_unseen_ready_plan.return_value = plan

        with patch(f"{_LIST}.assert_workspace_access"):
            result = UnseenPlanUseCase(repo, _make_uow()).execute(
                UnseenPlanInput(workspace_id=str(uuid.uuid4()), account_id=_ACCOUNT)
            )

        assert result == {
            "unseen": True,
            "plan": {"id": str(plan.id), "title": plan.title, "planned_count": plan.planned_count},
        }


class TestGetPlanUseCase:
    def test_returns_detail_with_selected_image_and_commemorative_date(self):
        content = _content()
        selected_image = MagicMock(selected=True, image_url="https://cdn/selected.png")
        content.images = [MagicMock(selected=False, image_url="https://cdn/other.png"), selected_image]
        item = _item(content)
        item.commemorative_date = MagicMock(name="Dia do Café", description="Celebração")
        plan = _plan()
        repo = _repo()
        repo.list_items.return_value = [item]

        with patch(f"{_LIST}.assert_plan_access", return_value=(plan, _workspace())):
            result = GetPlanUseCase(repo, _make_uow()).execute(
                GetPlanInput(plan_id=str(plan.id), account_id=_ACCOUNT)
            )

        assert result["id"] == str(plan.id)
        assert result["items"][0]["content"]["image_url"] == "https://cdn/selected.png"

    def test_falls_back_to_first_image_when_none_selected(self):
        content = _content()
        first_image = MagicMock(selected=False, image_url="https://cdn/first.png")
        content.images = [first_image]
        item = _item(content)
        plan = _plan()
        repo = _repo()
        repo.list_items.return_value = [item]

        with patch(f"{_LIST}.assert_plan_access", return_value=(plan, _workspace())):
            result = GetPlanUseCase(repo, _make_uow()).execute(
                GetPlanInput(plan_id=str(plan.id), account_id=_ACCOUNT)
            )

        assert result["items"][0]["content"]["image_url"] == "https://cdn/first.png"

    def test_raises_404_when_plan_missing(self):
        repo = _repo()

        with patch(f"{_LIST}.assert_plan_access", side_effect=ResourceNotFound("editorial plan not found")), \
             pytest.raises(ResourceNotFound):
            GetPlanUseCase(repo, _make_uow()).execute(GetPlanInput(plan_id=str(uuid.uuid4()), account_id=_ACCOUNT))


class TestMarkSeenUseCase:
    def test_sets_seen_at_when_unset(self):
        plan = _plan(seen_at=None)
        repo = _repo()

        with patch(f"{_LIST}.assert_plan_access", return_value=(plan, _workspace())):
            result = MarkSeenUseCase(repo, _make_uow()).execute(
                MarkSeenInput(plan_id=str(plan.id), account_id=_ACCOUNT)
            )

        assert result == {"ok": True}
        assert plan.seen_at is not None

    def test_does_not_overwrite_existing_seen_at(self):
        original = datetime(2026, 6, 1, tzinfo=UTC)
        plan = _plan(seen_at=original)
        repo = _repo()

        with patch(f"{_LIST}.assert_plan_access", return_value=(plan, _workspace())):
            MarkSeenUseCase(repo, _make_uow()).execute(MarkSeenInput(plan_id=str(plan.id), account_id=_ACCOUNT))

        assert plan.seen_at == original


class TestApproveItemUseCase:
    def _run(self, item, plan, workspace, content):
        repo = _repo()
        dispatcher = MagicMock()
        context = GenerationContext(
            profile=MagicMock(visual_identity="Warm editorial DNA", color_palette=["#111111"]),
            workspace=workspace,
            content=content,
            effective_positioning="",
            recent_history="",
            anchor_description="A rustic ceramic mug reference",
            logo_description="",
        )
        with (
            patch(f"{_ITEM}.assert_item_access", return_value=(item, plan, workspace)),
            patch(f"{_ITEM}.load_generation_context", return_value=context),
            patch(f"{_ITEM}.get_ai_provider"),
            patch(f"{_ITEM}.assert_can_generate"),
            patch(f"{_ITEM}.increment_usage"),
            patch("src.infra.gateways.jobs.factory.get_worker_dispatcher", return_value=dispatcher),
        ):
            result = ApproveItemUseCase(repo, _make_uow()).execute(
                ApproveItemInput(item_id=str(item.id), account_id=_ACCOUNT)
            )
        return result, dispatcher

    def test_uses_assembled_prompt_with_brand_context_not_raw_brief(self):
        content = _content()
        item = _item(content)
        plan = _plan(status="ready")
        workspace = _workspace()

        result, dispatcher = self._run(item, plan, workspace, content)

        key, payload = dispatcher.dispatch.call_args.args
        assert key == "content_generate_images"
        assert "A cup of coffee on a wooden table" in payload["image_prompt"]
        assert "A rustic ceramic mug reference" in payload["image_prompt"]
        assert "Warm editorial DNA" in payload["image_prompt"]
        assert "#111111" in payload["image_prompt"]
        assert content.status == ContentStatus.generating
        assert result == {"ok": True, "content_id": str(content.id), "status": "generating"}

    def test_includes_auto_schedule_with_planned_date_and_platforms(self):
        content = _content()
        item = _item(content)
        plan = _plan(status="ready")
        workspace = _workspace()

        _, dispatcher = self._run(item, plan, workspace, content)

        _, payload = dispatcher.dispatch.call_args.args
        assert payload["auto_schedule"]["planned_date"] == "2026-06-01"
        assert set(payload["auto_schedule"]["platforms"]) == {"instagram", "facebook", "linkedin"}

    def test_expired_plan_is_409(self):
        content = _content()
        item = _item(content)
        plan = _plan(status="expired")
        workspace = _workspace()
        repo = _repo()

        with patch(f"{_ITEM}.assert_item_access", return_value=(item, plan, workspace)), \
             pytest.raises(Conflict):
            ApproveItemUseCase(repo, _make_uow()).execute(
                ApproveItemInput(item_id=str(item.id), account_id=_ACCOUNT)
            )

    def test_already_approved_is_409(self):
        content = _content()
        item = _item(content, status="approved")
        plan = _plan(status="ready")
        workspace = _workspace()
        repo = _repo()

        with patch(f"{_ITEM}.assert_item_access", return_value=(item, plan, workspace)), \
             pytest.raises(Conflict):
            ApproveItemUseCase(repo, _make_uow()).execute(
                ApproveItemInput(item_id=str(item.id), account_id=_ACCOUNT)
            )

    def test_no_creative_brief_is_422(self):
        content = _content()
        content.creative_brief = ""
        item = _item(content)
        plan = _plan(status="ready")
        workspace = _workspace()
        repo = _repo()

        with patch(f"{_ITEM}.assert_item_access", return_value=(item, plan, workspace)), \
             pytest.raises(Unprocessable):
            ApproveItemUseCase(repo, _make_uow()).execute(
                ApproveItemInput(item_id=str(item.id), account_id=_ACCOUNT)
            )

    def test_missing_generation_context_is_422(self):
        content = _content()
        item = _item(content)
        plan = _plan(status="ready")
        workspace = _workspace()
        repo = _repo()

        with patch(f"{_ITEM}.assert_item_access", return_value=(item, plan, workspace)), \
             patch(f"{_ITEM}.load_generation_context", return_value=None), \
             patch(f"{_ITEM}.get_ai_provider"), \
             pytest.raises(Unprocessable):
            ApproveItemUseCase(repo, _make_uow()).execute(
                ApproveItemInput(item_id=str(item.id), account_id=_ACCOUNT)
            )

    def test_quota_error_propagates_before_dispatch(self):
        content = _content()
        item = _item(content)
        plan = _plan(status="ready")
        workspace = _workspace()
        repo = _repo()
        context = GenerationContext(
            profile=MagicMock(visual_identity="", color_palette=None),
            workspace=workspace, content=content,
            effective_positioning="", recent_history="",
            anchor_description="", logo_description="",
        )
        dispatcher = MagicMock()

        with (
            patch(f"{_ITEM}.assert_item_access", return_value=(item, plan, workspace)),
            patch(f"{_ITEM}.load_generation_context", return_value=context),
            patch(f"{_ITEM}.get_ai_provider"),
            patch(f"{_ITEM}.assert_can_generate", side_effect=CodedError(402, "QUOTA_EXCEEDED", "quota")),
            patch("src.infra.gateways.jobs.factory.get_worker_dispatcher", return_value=dispatcher),
            pytest.raises(CodedError),
        ):
            ApproveItemUseCase(repo, _make_uow()).execute(
                ApproveItemInput(item_id=str(item.id), account_id=_ACCOUNT)
            )

        dispatcher.dispatch.assert_not_called()


class TestRejectItemUseCase:
    def _run(self, item, plan, workspace, content, rejected_parts=None, ai_response='{"concept": "New concept"}'):
        repo = _repo()
        with (
            patch(f"{_ITEM}.assert_item_access", return_value=(item, plan, workspace)),
            patch(f"{_ITEM}.get_ai_provider") as get_provider,
        ):
            get_provider.return_value.generate_content.return_value = ai_response
            result = RejectItemUseCase(repo, _make_uow()).execute(
                RejectItemInput(
                    item_id=str(item.id),
                    account_id=_ACCOUNT,
                    rejected_parts=rejected_parts or ["concept"],
                    revision_note="please make it warmer",
                )
            )
        return result

    def test_briefing_rejection_increments_briefing_revision_count(self):
        content = _content()
        item = _item(content)
        plan = _plan(status="ready")
        workspace = _workspace()

        self._run(
            item, plan, workspace, content,
            rejected_parts=["briefing"],
            ai_response='{"creative_brief": "New brief"}',
        )

        assert item.briefing_revision_count == 1
        assert item.revision_count == 1

    def test_concept_only_rejection_does_not_increment_briefing_count(self):
        content = _content()
        item = _item(content)
        plan = _plan(status="ready")
        workspace = _workspace()

        self._run(item, plan, workspace, content, rejected_parts=["concept"])

        assert item.briefing_revision_count == 0

    def test_updates_concept_from_ai_response(self):
        content = _content()
        content.concept = "old"
        item = _item(content)
        plan = _plan(status="ready")
        workspace = _workspace()

        result = self._run(item, plan, workspace, content)

        assert content.concept == "New concept"
        assert content.title == "New concept"
        assert item.approval_status == "pending"
        assert item.revision_count == 1
        assert result["updated_parts"] == ["concept"]

    def test_extracts_json_from_markdown_fenced_response(self):
        content = _content()
        item = _item(content)
        plan = _plan(status="ready")
        workspace = _workspace()

        self._run(item, plan, workspace, content, ai_response='blah blah {"concept": "Fenced concept"} blah')

        assert content.concept == "Fenced concept"

    def test_invalid_json_raises_502(self):
        content = _content()
        item = _item(content)
        plan = _plan(status="ready")
        workspace = _workspace()

        with pytest.raises(CodedError) as exc:
            self._run(item, plan, workspace, content, ai_response="not json at all")

        assert exc.value.status_code == 502

    def test_invalid_rejected_part_is_422(self):
        content = _content()
        item = _item(content)
        repo = _repo()

        with pytest.raises(Unprocessable):
            RejectItemUseCase(repo, _make_uow()).execute(
                RejectItemInput(item_id=str(item.id), account_id=_ACCOUNT, rejected_parts=["not_a_real_part"])
            )

    def test_empty_rejected_parts_is_422(self):
        repo = _repo()

        with pytest.raises(Unprocessable):
            RejectItemUseCase(repo, _make_uow()).execute(
                RejectItemInput(item_id=str(uuid.uuid4()), account_id=_ACCOUNT, rejected_parts=[])
            )

    def test_expired_plan_is_409(self):
        content = _content()
        item = _item(content)
        plan = _plan(status="expired")
        workspace = _workspace()
        repo = _repo()

        with patch(f"{_ITEM}.assert_item_access", return_value=(item, plan, workspace)), \
             pytest.raises(Conflict):
            RejectItemUseCase(repo, _make_uow()).execute(
                RejectItemInput(item_id=str(item.id), account_id=_ACCOUNT, rejected_parts=["concept"])
            )

    def test_already_approved_is_409(self):
        content = _content()
        item = _item(content, status="approved")
        plan = _plan(status="ready")
        workspace = _workspace()
        repo = _repo()

        with patch(f"{_ITEM}.assert_item_access", return_value=(item, plan, workspace)), \
             pytest.raises(Conflict):
            RejectItemUseCase(repo, _make_uow()).execute(
                RejectItemInput(item_id=str(item.id), account_id=_ACCOUNT, rejected_parts=["concept"])
            )


class TestReplanWithFeedbackUseCase:
    def _run(self, plan, workspace, items, feedback="Quero um tom mais divertido", ai_response=None):
        repo = _repo()
        repo.list_items.return_value = items
        repo.session.query.return_value.filter.return_value.first.return_value = None

        if ai_response is None:
            pending_count = sum(1 for i in items if i.approval_status == "pending")
            ai_response = json.dumps({
                "items": [
                    {"concept": f"New concept {i}", "caption": "Caption", "creative_brief": "Brief", "rationale": "Why"}
                    for i in range(pending_count)
                ]
            })

        with (
            patch(f"{_REPLAN}.assert_plan_access", return_value=(plan, workspace)),
            patch(f"{_REPLAN}.get_ai_provider") as get_provider,
        ):
            get_provider.return_value.generate_content.return_value = ai_response
            result = ReplanWithFeedbackUseCase(repo, _make_uow()).execute(
                ReplanWithFeedbackInput(plan_id=str(plan.id), account_id=_ACCOUNT, feedback=feedback)
            )
        return result

    def test_regenerates_only_pending_items_and_keeps_approved_untouched(self):
        plan = _plan(status="ready")
        workspace = _workspace()
        pending_content = _content()
        pending_content.concept = "old pending"
        pending_item = _item(pending_content, status="pending")
        pending_item.briefing_revision_count = 2

        approved_content = _content()
        approved_content.concept = "old approved"
        approved_item = _item(approved_content, status="approved")

        result = self._run(plan, workspace, [pending_item, approved_item])

        assert pending_content.concept == "New concept 0"
        assert approved_content.concept == "old approved"
        assert result == {"ok": True, "replanned_count": 1}

    def test_resets_revision_counters_on_replanned_items(self):
        plan = _plan(status="ready")
        workspace = _workspace()
        item = _item(_content(), status="pending")
        item.briefing_revision_count = 2
        item.revision_count = 3
        item.rejected_parts = ["briefing"]

        self._run(plan, workspace, [item])

        assert item.briefing_revision_count == 0
        assert item.revision_count == 0
        assert item.rejected_parts is None

    def test_raises_conflict_when_no_item_reached_briefing_threshold(self):
        plan = _plan(status="ready")
        workspace = _workspace()
        item = _item(_content(), status="pending")
        item.briefing_revision_count = 1

        with pytest.raises(Conflict):
            self._run(plan, workspace, [item])

    def test_raises_unprocessable_when_no_pending_items(self):
        plan = _plan(status="ready")
        workspace = _workspace()
        item = _item(_content(), status="approved")
        item.briefing_revision_count = 2

        with pytest.raises(Unprocessable):
            self._run(plan, workspace, [item])

    def test_raises_conflict_when_plan_expired(self):
        plan = _plan(status="expired")
        workspace = _workspace()
        item = _item(_content(), status="pending")
        item.briefing_revision_count = 2

        with pytest.raises(Conflict):
            self._run(plan, workspace, [item])

    def test_raises_unprocessable_when_feedback_is_blank(self):
        plan = _plan(status="ready")
        workspace = _workspace()
        item = _item(_content(), status="pending")
        item.briefing_revision_count = 2

        with pytest.raises(Unprocessable):
            self._run(plan, workspace, [item], feedback="   ")

    def test_raises_502_when_ai_returns_wrong_item_count(self):
        plan = _plan(status="ready")
        workspace = _workspace()
        item = _item(_content(), status="pending")
        item.briefing_revision_count = 2

        with pytest.raises(CodedError) as exc:
            self._run(plan, workspace, [item], ai_response='{"items": []}')

        assert exc.value.status_code == 502
