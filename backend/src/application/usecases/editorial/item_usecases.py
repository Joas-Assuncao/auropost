"""POST /editorial-plan-items/{item_id}/approve, POST /editorial-plan-items/{item_id}/reject."""

from __future__ import annotations

import contextlib
import json
import re
import uuid
from dataclasses import dataclass

from src.application.errors.application.coded_error import CodedError
from src.application.errors.application.conflict import Conflict
from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.errors.application.unprocessable import Unprocessable
from src.application.errors.error_code import ErrorCode
from src.application.services.authorization import require_user_id
from src.application.services.content.formats import spec_for
from src.application.services.content.generation import load_generation_context
from src.application.services.editorial_authorization import assert_item_access
from src.application.services.quota import assert_can_generate, increment_usage
from src.infra.database.models.legacy.content import ContentStatus
from src.infra.database.models.legacy.organization import OnboardingProfile
from src.infra.database.repositories.editorial_repository import EditorialRepository
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.infra.gateways.ai.factory import get_ai_provider
from src.infra.gateways.ai.prompts import (
    assemble_image_prompt,
    build_item_revision_prompt,
)
from src.infra.gateways.jobs.base import WorkerKey
from src.kernel.di.injectable import injectable

_VALID_PARTS = {"briefing", "caption", "concept"}


@dataclass
class ApproveItemInput:
    item_id: str
    account_id: str


@injectable
class ApproveItemUseCase:
    def __init__(self, editorial_repository: EditorialRepository, uow: UnitOfWork) -> None:
        self.repo = editorial_repository
        self.uow = uow

    def execute(self, input: ApproveItemInput) -> dict:
        user_id = require_user_id(input.account_id)
        item_id = uuid.UUID(input.item_id)

        with self.uow:
            item, plan, workspace = assert_item_access(self.repo, item_id, user_id)

            if plan.status == "expired":
                raise Conflict("editorial plan has expired")
            if item.approval_status == "approved":
                raise Conflict("item already approved")

            content = item.content
            if not content:
                raise ResourceNotFound("content not found")

            scene_description = content.creative_brief or ""
            if not scene_description:
                raise Unprocessable("no creative brief available for image generation")

            context = load_generation_context(self.repo.session, workspace.id, content.id, get_ai_provider())
            if context is None:
                raise Unprocessable("missing brand profile for image generation")

            image_prompt = assemble_image_prompt(
                scene_description=scene_description,
                design_direction="",
                visual_format=content.visual_format or "editorial_photo",
                overlay_text=None,
                visual_identity=context.profile.visual_identity or "",
                anchor_description=context.anchor_description,
                logo_description=context.logo_description,
                color_palette=context.profile.color_palette,
                has_logo_reference=bool(context.workspace.logo_url),
            )

            assert_can_generate(self.repo.session, workspace.organization_id)

            content.status = ContentStatus.generating
            item.approval_status = "approved"
            increment_usage(self.repo.session, workspace.organization_id)

            content_id = content.id
            workspace_id = workspace.id
            auto_schedule = {
                "platforms": sorted(spec_for(content.content_type).publishable_platforms),
                "planned_date": item.planned_date.isoformat(),
            }

        from src.infra.gateways.jobs.factory import (
            get_worker_dispatcher,  # noqa: PLC0415
        )

        get_worker_dispatcher().dispatch(
            WorkerKey.content_generate_images,
            {
                "content_id": str(content_id),
                "workspace_id": str(workspace_id),
                "image_prompt": image_prompt,
                "n": 1,
                "auto_schedule": auto_schedule,
            },
        )

        return {"ok": True, "content_id": str(content_id), "status": "generating"}


@dataclass
class RejectItemInput:
    item_id: str
    account_id: str
    rejected_parts: list[str]
    revision_note: str | None = None


@injectable
class RejectItemUseCase:
    def __init__(self, editorial_repository: EditorialRepository, uow: UnitOfWork) -> None:
        self.repo = editorial_repository
        self.uow = uow

    def execute(self, input: RejectItemInput) -> dict:
        invalid = set(input.rejected_parts) - _VALID_PARTS
        if invalid:
            raise Unprocessable(f"Invalid rejected_parts: {invalid}")
        if not input.rejected_parts:
            raise Unprocessable("rejected_parts must not be empty")

        user_id = require_user_id(input.account_id)
        item_id = uuid.UUID(input.item_id)

        with self.uow:
            item, plan, workspace = assert_item_access(self.repo, item_id, user_id)

            if plan.status == "expired":
                raise Conflict("editorial plan has expired")
            if item.approval_status == "approved":
                raise Conflict("cannot reject an already approved item")

            content = item.content
            if not content:
                raise ResourceNotFound("content not found")

            profile = (
                self.repo.session.query(OnboardingProfile)
                .filter(OnboardingProfile.workspace_id == workspace.id)
                .first()
            )

            prompt = build_item_revision_prompt(
                concept=content.concept or "",
                caption=content.caption or "",
                creative_brief=content.creative_brief or "",
                rejected_parts=input.rejected_parts,
                revision_note=input.revision_note,
                industry=workspace.industry,
                voice_tones=profile.voice_tones if profile else None,
                visual_identity=profile.visual_identity if profile else "",
            )

            provider = get_ai_provider()
            raw = provider.generate_content(
                "You are a social media content strategist. Return only raw JSON.",
                prompt,
            )

            parsed = None
            try:
                parsed = json.loads(raw)
            except json.JSONDecodeError:
                m = re.search(r"\{.*\}", raw, re.DOTALL)
                if m:
                    with contextlib.suppress(json.JSONDecodeError):
                        parsed = json.loads(m.group(0))

            if not parsed:
                raise CodedError(502, ErrorCode.GENERATION_AI_PARSE_FAILED, "AI revision failed")

            if "concept" in input.rejected_parts and "concept" in parsed:
                content.concept = parsed["concept"]
                content.title = parsed["concept"][:100]
            if "caption" in input.rejected_parts and "caption" in parsed:
                content.caption = parsed["caption"]
            if "briefing" in input.rejected_parts and "creative_brief" in parsed:
                content.creative_brief = parsed["creative_brief"]

            item.rejected_parts = input.rejected_parts
            item.revision_note = input.revision_note
            item.revision_count = (item.revision_count or 0) + 1
            if "briefing" in input.rejected_parts:
                item.briefing_revision_count = (item.briefing_revision_count or 0) + 1
            item.approval_status = "pending"

            return {
                "ok": True,
                "content_id": str(content.id),
                "revision_count": item.revision_count,
                "updated_parts": input.rejected_parts,
            }
