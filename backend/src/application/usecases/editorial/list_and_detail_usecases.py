"""GET /workspaces/{workspace_id}/editorial-plans (+ /unseen), GET/POST /editorial-plans/{plan_id}(/mark-seen)."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import UTC, datetime

from src.application.services.authorization import (
    assert_workspace_access,
    require_user_id,
)
from src.application.services.editorial_authorization import assert_plan_access
from src.infra.database.repositories.editorial_repository import EditorialRepository
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable


def _plan_summary(plan) -> dict:
    return {
        "id": str(plan.id),
        "workspace_id": str(plan.workspace_id),
        "period_start": str(plan.period_start),
        "period_end": str(plan.period_end),
        "status": plan.status,
        "title": plan.title,
        "summary": plan.summary,
        "planned_count": plan.planned_count,
        "seen_at": plan.seen_at.isoformat() if plan.seen_at else None,
        "created_at": plan.created_at.isoformat(),
    }


@dataclass
class ListPlansInput:
    workspace_id: str
    account_id: str


@injectable
class ListPlansUseCase:
    def __init__(self, editorial_repository: EditorialRepository, uow: UnitOfWork) -> None:
        self.repo = editorial_repository
        self.uow = uow

    def execute(self, input: ListPlansInput) -> dict:
        user_id = require_user_id(input.account_id)
        workspace_id = uuid.UUID(input.workspace_id)
        with self.uow:
            assert_workspace_access(self.repo.session, workspace_id, user_id)
            plans = self.repo.list_active_plans(workspace_id)
            return {"plans": [_plan_summary(p) for p in plans]}


@dataclass
class UnseenPlanInput:
    workspace_id: str
    account_id: str


@injectable
class UnseenPlanUseCase:
    def __init__(self, editorial_repository: EditorialRepository, uow: UnitOfWork) -> None:
        self.repo = editorial_repository
        self.uow = uow

    def execute(self, input: UnseenPlanInput) -> dict:
        user_id = require_user_id(input.account_id)
        workspace_id = uuid.UUID(input.workspace_id)
        with self.uow:
            assert_workspace_access(self.repo.session, workspace_id, user_id)
            plan = self.repo.find_unseen_ready_plan(workspace_id)
            if not plan:
                return {"unseen": False, "plan": None}
            return {
                "unseen": True,
                "plan": {"id": str(plan.id), "title": plan.title, "planned_count": plan.planned_count},
            }


@dataclass
class GetPlanInput:
    plan_id: str
    account_id: str


@injectable
class GetPlanUseCase:
    def __init__(self, editorial_repository: EditorialRepository, uow: UnitOfWork) -> None:
        self.repo = editorial_repository
        self.uow = uow

    def execute(self, input: GetPlanInput) -> dict:
        user_id = require_user_id(input.account_id)
        plan_id = uuid.UUID(input.plan_id)
        with self.uow:
            plan, _ = assert_plan_access(self.repo, plan_id, user_id)
            items = self.repo.list_items(plan_id)
            items_out = []
            for item in items:
                content = item.content
                selected_image = None
                if content and content.images:
                    selected_image = next((img for img in content.images if img.selected), content.images[0])
                items_out.append({
                    "id": str(item.id),
                    "planned_date": str(item.planned_date),
                    "position": item.position,
                    "rationale": item.rationale,
                    "approval_status": item.approval_status,
                    "rejected_parts": item.rejected_parts,
                    "revision_note": item.revision_note,
                    "revision_count": item.revision_count,
                    "briefing_revision_count": item.briefing_revision_count,
                    "commemorative_date": (
                        {"name": item.commemorative_date.name, "description": item.commemorative_date.description}
                        if item.commemorative_date else None
                    ),
                    "content": {
                        "id": str(content.id),
                        "title": content.title,
                        "caption": content.caption,
                        "concept": content.concept,
                        "visual_format": content.visual_format,
                        "creative_brief": content.creative_brief,
                        "status": content.status,
                        "image_url": selected_image.image_url if selected_image else None,
                    } if content else None,
                })
            return {**_plan_summary(plan), "items": items_out}


@dataclass
class MarkSeenInput:
    plan_id: str
    account_id: str


@injectable
class MarkSeenUseCase:
    def __init__(self, editorial_repository: EditorialRepository, uow: UnitOfWork) -> None:
        self.repo = editorial_repository
        self.uow = uow

    def execute(self, input: MarkSeenInput) -> dict:
        user_id = require_user_id(input.account_id)
        plan_id = uuid.UUID(input.plan_id)
        with self.uow:
            plan, _ = assert_plan_access(self.repo, plan_id, user_id)
            if plan.seen_at is None:
                plan.seen_at = datetime.now(UTC)
        return {"ok": True}
