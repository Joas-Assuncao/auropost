"""GET/PUT /onboarding/step/2 — DNA da marca e identidade visual."""

from __future__ import annotations

from dataclasses import dataclass, field

from src.application.usecases.onboarding.common import (
    OnboardingActor,
    log_step_complete,
    step_response,
    workspace_for,
)
from src.infra.database.repositories.onboarding_repository import OnboardingRepository
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable

_MAX_COLORS = 6
_LIST_FIELDS = ("voice_tones", "color_palette", "approved_vocabulary", "forbidden_terms")
_TEXT_FIELDS = ("visual_style", "positioning", "business_description", "products_services")


@injectable
class GetStep2UseCase:
    def __init__(self, onboarding_repository: OnboardingRepository, uow: UnitOfWork) -> None:
        self.repo = onboarding_repository
        self.uow = uow

    def execute(self, actor: OnboardingActor) -> dict:
        with self.uow:
            workspace = workspace_for(self.repo, actor)
            profile = self.repo.get_profile(workspace.id)
            if profile is None:
                return {
                    "workspace_id": str(workspace.id),
                    "analysis_status": "pending",
                    **dict.fromkeys(_LIST_FIELDS),
                    **dict.fromkeys(_TEXT_FIELDS),
                    "logo_url": workspace.logo_url,
                    "ai_generated_fields": None,
                    "anchor_image_url": None,
                    "anchor_description": None,
                    "anchor_status": "pending",
                }
            return {
                "workspace_id": str(workspace.id),
                "analysis_status": profile.analysis_status,
                "voice_tones": profile.voice_tones,
                "color_palette": profile.color_palette,
                "visual_style": profile.visual_style,
                "approved_vocabulary": profile.approved_vocabulary,
                "forbidden_terms": profile.forbidden_terms,
                "positioning": profile.positioning,
                "business_description": profile.business_description or None,
                "products_services": profile.products_services or None,
                "logo_url": workspace.logo_url,
                "ai_generated_fields": profile.ai_generated_fields,
                "anchor_image_url": profile.anchor_image_url,
                "anchor_description": profile.anchor_description,
                "anchor_status": profile.anchor_status or "pending",
            }


@dataclass
class SaveStep2Input:
    actor: OnboardingActor
    voice_tones: list[str] | None = None
    color_palette: list[str] | None = None
    visual_style: str | None = None
    approved_vocabulary: list[str] | None = None
    forbidden_terms: list[str] | None = None
    positioning: str | None = None
    business_description: str | None = None
    products_services: str | None = None
    logo_url: str | None = None
    advance_to: int = 2
    edited_fields: list[str] = field(default_factory=list)


@injectable
class SaveStep2UseCase:
    def __init__(self, onboarding_repository: OnboardingRepository, uow: UnitOfWork) -> None:
        self.repo = onboarding_repository
        self.uow = uow

    def execute(self, input: SaveStep2Input) -> dict:
        with self.uow:
            workspace = workspace_for(self.repo, input.actor)
            profile = self.repo.get_or_create_profile(workspace.id)

            if input.voice_tones is not None:
                profile.voice_tones = input.voice_tones
            if input.color_palette is not None:
                profile.color_palette = input.color_palette[:_MAX_COLORS]
            if input.visual_style is not None:
                profile.visual_style = input.visual_style
            if input.approved_vocabulary is not None:
                profile.approved_vocabulary = input.approved_vocabulary
            if input.forbidden_terms is not None:
                profile.forbidden_terms = input.forbidden_terms
            if input.positioning is not None:
                profile.positioning = input.positioning
            if input.business_description is not None:
                profile.business_description = input.business_description
            if input.products_services is not None:
                profile.products_services = input.products_services
            if input.logo_url is not None:
                workspace.logo_url = input.logo_url

            # Campo editado pelo usuário deixa de contar como gerado por IA.
            if input.edited_fields:
                ai_fields = dict(profile.ai_generated_fields or {})
                for name in input.edited_fields:
                    if ai_fields.get(name) is True:
                        ai_fields[name] = False
                profile.ai_generated_fields = ai_fields

            if workspace.onboarding_step < input.advance_to:
                workspace.onboarding_step = input.advance_to
            result = step_response(workspace)

        log_step_complete(2, result["workspace_id"])
        return result
