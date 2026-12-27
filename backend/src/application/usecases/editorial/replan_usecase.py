"""POST /editorial-plans/{plan_id}/replan.

Após 2 revisões de briefing no mesmo item, o usuário pode enviar um texto
de feedback para refazer todos os itens *pendentes* do plano de uma vez —
itens já aprovados nunca são tocados. Sem consumo de crédito (créditos só
são debitados na aprovação, como no fluxo normal).
"""
from __future__ import annotations

import contextlib
import json
import re
import uuid
from dataclasses import dataclass

from src.application.errors.application.coded_error import CodedError
from src.application.errors.application.conflict import Conflict
from src.application.errors.application.unprocessable import Unprocessable
from src.application.errors.error_code import ErrorCode
from src.application.services.authorization import require_user_id
from src.application.services.editorial_authorization import assert_plan_access
from src.infra.database.models.legacy.organization import OnboardingProfile
from src.infra.database.repositories.editorial_repository import EditorialRepository
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.infra.gateways.ai.factory import get_ai_provider
from src.infra.gateways.ai.prompts import (
    REPLAN_FEEDBACK_SYSTEM,
    build_replan_feedback_prompt,
)
from src.kernel.di.injectable import injectable

_BRIEFING_REVISIONS_TO_UNLOCK = 2


def _parse_items_response(raw: str) -> list[dict] | None:
    try:
        parsed = json.loads(raw)
        return parsed.get("items") if isinstance(parsed, dict) else None
    except json.JSONDecodeError:
        pass
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if match:
        with contextlib.suppress(json.JSONDecodeError):
            parsed = json.loads(match.group(0))
            return parsed.get("items") if isinstance(parsed, dict) else None
    return None


@dataclass
class ReplanWithFeedbackInput:
    plan_id: str
    account_id: str
    feedback: str


@injectable
class ReplanWithFeedbackUseCase:
    def __init__(self, editorial_repository: EditorialRepository, uow: UnitOfWork) -> None:
        self.repo = editorial_repository
        self.uow = uow

    def execute(self, input: ReplanWithFeedbackInput) -> dict:
        feedback = (input.feedback or "").strip()
        if not feedback:
            raise Unprocessable("feedback must not be empty")

        user_id = require_user_id(input.account_id)
        plan_id = uuid.UUID(input.plan_id)

        with self.uow:
            plan, workspace = assert_plan_access(self.repo, plan_id, user_id)

            if plan.status == "expired":
                raise Conflict("editorial plan has expired")

            items = self.repo.list_items(plan_id)
            unlocked = any(
                (item.briefing_revision_count or 0) >= _BRIEFING_REVISIONS_TO_UNLOCK for item in items
            )
            if not unlocked:
                raise Conflict("replan is only available after 2 briefing revisions on some item")

            pending_items = [item for item in items if item.approval_status == "pending"]
            if not pending_items:
                raise Unprocessable("no pending items to replan")

            profile = (
                self.repo.session.query(OnboardingProfile)
                .filter(OnboardingProfile.workspace_id == workspace.id)
                .first()
            )

            prompt = build_replan_feedback_prompt(
                pending_items=[
                    {"planned_date": str(item.planned_date), "concept": item.content.concept or ""}
                    for item in pending_items
                ],
                feedback=feedback,
                industry=workspace.industry,
                positioning=profile.positioning if profile else workspace.industry,
                voice_tones=profile.voice_tones if profile else None,
                visual_identity=profile.visual_identity if profile else "",
            )

            provider = get_ai_provider()
            raw = provider.generate_content(REPLAN_FEEDBACK_SYSTEM, prompt, json_mode=True)
            new_items = _parse_items_response(raw)

            if not new_items or len(new_items) != len(pending_items):
                raise CodedError(502, ErrorCode.GENERATION_AI_PARSE_FAILED, "AI replan failed")

            for item, new_data in zip(pending_items, new_items, strict=True):
                content = item.content
                content.concept = new_data.get("concept", content.concept)
                content.title = (new_data.get("concept") or content.title or "")[:100]
                content.caption = new_data.get("caption", content.caption)
                content.creative_brief = new_data.get("creative_brief", content.creative_brief)
                item.rationale = new_data.get("rationale", item.rationale)
                item.rejected_parts = None
                item.revision_note = None
                item.revision_count = 0
                item.briefing_revision_count = 0

            return {"ok": True, "replanned_count": len(pending_items)}
