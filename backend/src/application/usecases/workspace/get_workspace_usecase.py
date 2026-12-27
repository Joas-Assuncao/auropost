"""GetWorkspaceUseCase — retorna detalhe do workspace + onboarding."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from sqlalchemy.orm import joinedload

from src.application.errors.application.forbidden import Forbidden
from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.services.authorization import get_user_org_ids, require_user_id
from src.infra.database.models.legacy.organization import Workspace
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable


@dataclass
class GetWorkspaceInput:
    workspace_id: str
    account_id: str


@injectable
class GetWorkspaceUseCase:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow

    def execute(self, input: GetWorkspaceInput) -> dict:
        user_id = require_user_id(input.account_id)
        ws_id = uuid.UUID(input.workspace_id)

        with self.uow as session:
            workspace = (
                session.query(Workspace)
                .options(
                    joinedload(Workspace.onboarding_profile),
                    joinedload(Workspace.personas),
                )
                .filter(Workspace.id == ws_id, Workspace.deleted_at.is_(None))
                .first()
            )
            if workspace is None:
                raise ResourceNotFound("workspace not found")
            if workspace.organization_id not in get_user_org_ids(session, user_id):
                raise Forbidden("access denied")

            onboarding: dict | None = None
            if workspace.onboarding_profile is not None:
                p = workspace.onboarding_profile
                personas = [
                    {
                        "id": str(persona.id),
                        "name": persona.name,
                        "description": persona.description,
                        "age_range": persona.age_range,
                        "preferred_channels": persona.preferred_channels,
                        "pain_points": persona.pain_points,
                        "is_ai_generated": persona.is_ai_generated,
                    }
                    for persona in workspace.personas
                ]
                onboarding = {
                    "business_description": p.business_description,
                    "products_services": p.products_services,
                    "competitors": p.competitors,
                    "visual_identity": p.visual_identity,
                    "voice_tones": p.voice_tones,
                    "color_palette": p.color_palette,
                    "visual_style": p.visual_style,
                    "approved_vocabulary": p.approved_vocabulary,
                    "forbidden_terms": p.forbidden_terms,
                    "positioning": p.positioning,
                    "ai_generated_fields": p.ai_generated_fields,
                    "analysis_status": p.analysis_status,
                    "personas": personas,
                    "anchor_image_url": getattr(p, "anchor_image_url", None),
                    "anchor_description": getattr(p, "anchor_description", None),
                    "anchor_status": getattr(p, "anchor_status", "pending"),
                    "logo_url": getattr(workspace, "logo_url", None),
                    "logo_description": getattr(p, "logo_description", None),
                    "logo_status": getattr(p, "logo_status", "pending"),
                }

            return {
                "id": str(workspace.id),
                "name": workspace.name,
                "industry": workspace.industry,
                "organization_id": str(workspace.organization_id),
                "onboarding": onboarding,
            }
