"""Step 3 — personas (list com sugestões de IA, create, update, delete) e avanço."""

from __future__ import annotations

import json
import logging
import re
import uuid
from dataclasses import dataclass, field

from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.errors.application.unprocessable import Unprocessable
from src.application.usecases.onboarding.common import (
    OnboardingActor,
    log_step_complete,
    step_response,
    workspace_for,
)
from src.infra.database.models.legacy.organization import Persona, Workspace
from src.infra.database.repositories.onboarding_repository import OnboardingRepository
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable

logger = logging.getLogger(__name__)


def parse_personas_response(raw: str) -> list[dict] | None:
    candidates = [raw]
    fenced = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", raw, re.DOTALL)
    if fenced:
        candidates.append(fenced.group(1))
    braces = re.search(r"\{.*\}", raw, re.DOTALL)
    if braces:
        candidates.append(braces.group(0))
    for candidate in candidates:
        try:
            parsed = json.loads(candidate)
        except json.JSONDecodeError:
            continue
        personas = parsed.get("personas") if isinstance(parsed, dict) else None
        if isinstance(personas, list) and personas:
            return personas
    return None


def persona_to_dict(persona: Persona) -> dict:
    return {
        "id": str(persona.id),
        "workspace_id": str(persona.workspace_id),
        "name": persona.name,
        "description": persona.description,
        "age_range": persona.age_range,
        "preferred_channels": persona.preferred_channels,
        "pain_points": persona.pain_points,
        "is_ai_generated": persona.is_ai_generated,
    }


def _parse_persona_id(persona_id: str) -> uuid.UUID:
    try:
        return uuid.UUID(persona_id)
    except ValueError as exc:
        raise ResourceNotFound("Persona not found") from exc


@injectable
class ListPersonasUseCase:
    """Sem personas ainda, semeia sugestões de IA uma única vez por workspace (`personas_seeded`)."""

    def __init__(self, onboarding_repository: OnboardingRepository, uow: UnitOfWork) -> None:
        self.repo = onboarding_repository
        self.uow = uow

    def execute(self, actor: OnboardingActor) -> dict:
        with self.uow:
            workspace = workspace_for(self.repo, actor)
            personas = self.repo.list_personas(workspace.id)
            if not personas:
                self._maybe_seed(workspace)
                personas = self.repo.list_personas(workspace.id)
            return {"personas": [persona_to_dict(p) for p in personas]}

    def _maybe_seed(self, workspace: Workspace) -> None:
        profile = self.repo.get_profile(workspace.id)
        if profile is None or not profile.positioning:
            return
        if profile.ai_generated_fields and profile.ai_generated_fields.get("personas_seeded"):
            return

        from src.infra.gateways.ai.factory import get_ai_provider  # noqa: PLC0415
        from src.infra.gateways.ai.prompts import (  # noqa: PLC0415
            PERSONA_SUGGESTIONS_SYSTEM,
            build_persona_suggestions_prompt,
        )

        try:
            prompt = build_persona_suggestions_prompt(
                industry=workspace.industry,
                business_name=workspace.name,
                positioning=profile.positioning or "",
                voice_tones=profile.voice_tones,
                business_description=profile.business_description or "",
            )
            parsed = parse_personas_response(get_ai_provider().generate_content(PERSONA_SUGGESTIONS_SYSTEM, prompt))
        except Exception:  # noqa: BLE001 — sugestão é best-effort
            logger.exception("Persona suggestion generation failed for workspace_id=%s", workspace.id)
            parsed = None
        if not parsed:
            return

        for item in parsed:
            if not item.get("name"):
                continue
            self.repo.add_persona(
                Persona(
                    workspace_id=workspace.id,
                    name=item["name"],
                    description=item.get("description", ""),
                    age_range=item.get("age_range"),
                    preferred_channels=item.get("preferred_channels") or [],
                    pain_points=item.get("pain_points") or [],
                    is_ai_generated=True,
                )
            )
        profile.ai_generated_fields = {**(profile.ai_generated_fields or {}), "personas_seeded": True}
        self.repo.flush()


@dataclass
class CreatePersonaInput:
    actor: OnboardingActor
    name: str
    description: str | None = None
    age_range: str | None = None
    preferred_channels: list[str] = field(default_factory=list)
    pain_points: list[str] = field(default_factory=list)


@injectable
class CreatePersonaUseCase:
    def __init__(self, onboarding_repository: OnboardingRepository, uow: UnitOfWork) -> None:
        self.repo = onboarding_repository
        self.uow = uow

    def execute(self, input: CreatePersonaInput) -> dict:
        with self.uow:
            workspace = workspace_for(self.repo, input.actor)
            persona = self.repo.add_persona(
                Persona(
                    workspace_id=workspace.id,
                    name=input.name,
                    description=input.description or "",
                    age_range=input.age_range,
                    preferred_channels=input.preferred_channels or [],
                    pain_points=input.pain_points or [],
                    is_ai_generated=False,
                )
            )
            self.repo.refresh(persona)
            return persona_to_dict(persona)


@dataclass
class UpdatePersonaInput:
    actor: OnboardingActor
    persona_id: str
    name: str | None = None
    description: str | None = None
    age_range: str | None = None
    preferred_channels: list[str] | None = None
    pain_points: list[str] | None = None


@injectable
class UpdatePersonaUseCase:
    def __init__(self, onboarding_repository: OnboardingRepository, uow: UnitOfWork) -> None:
        self.repo = onboarding_repository
        self.uow = uow

    def execute(self, input: UpdatePersonaInput) -> dict:
        persona_id = _parse_persona_id(input.persona_id)
        with self.uow:
            workspace = workspace_for(self.repo, input.actor)
            persona = self.repo.find_persona(workspace.id, persona_id)
            if persona is None:
                raise ResourceNotFound("Persona not found")
            for name in ("name", "description", "age_range", "preferred_channels", "pain_points"):
                value = getattr(input, name)
                if value is not None:
                    setattr(persona, name, value)
            persona.is_ai_generated = False
            self.repo.refresh(persona)
            return persona_to_dict(persona)


@dataclass
class PersonaActionInput:
    actor: OnboardingActor
    persona_id: str


@injectable
class DeletePersonaUseCase:
    def __init__(self, onboarding_repository: OnboardingRepository, uow: UnitOfWork) -> None:
        self.repo = onboarding_repository
        self.uow = uow

    def execute(self, input: PersonaActionInput) -> None:
        persona_id = _parse_persona_id(input.persona_id)
        with self.uow:
            workspace = workspace_for(self.repo, input.actor)
            persona = self.repo.find_persona(workspace.id, persona_id)
            if persona is None:
                raise ResourceNotFound("Persona not found")
            self.repo.delete_persona(persona)


@injectable
class AdvanceStep3UseCase:
    def __init__(self, onboarding_repository: OnboardingRepository, uow: UnitOfWork) -> None:
        self.repo = onboarding_repository
        self.uow = uow

    def execute(self, actor: OnboardingActor) -> dict:
        with self.uow:
            workspace = workspace_for(self.repo, actor)
            if not self.repo.list_personas(workspace.id):
                raise Unprocessable("At least one persona is required to advance")
            if workspace.onboarding_step <= 3:
                workspace.onboarding_step = 4
            result = step_response(workspace)
        log_step_complete(3, result["workspace_id"])
        return result
