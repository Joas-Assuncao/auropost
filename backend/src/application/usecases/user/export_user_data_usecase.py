"""ExportUserDataUseCase — GET /user/data-export (LGPD)."""

from __future__ import annotations

from dataclasses import dataclass

from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.services.authorization import get_user_org_ids, require_user_id
from src.infra.database.repositories.user_data_repository import UserDataRepository
from src.infra.database.repositories.workspace_repository import WorkspaceRepository
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable


@dataclass
class ExportUserDataInput:
    account_id: str


@injectable
class ExportUserDataUseCase:
    def __init__(
        self,
        workspace_repository: WorkspaceRepository,
        user_data_repository: UserDataRepository,
        uow: UnitOfWork,
    ) -> None:
        self.workspaces = workspace_repository
        self.data = user_data_repository
        self.uow = uow

    def execute(self, input: ExportUserDataInput) -> dict:
        user_id = require_user_id(input.account_id)
        with self.uow as session:
            org_ids = get_user_org_ids(session, user_id)
            if not org_ids:
                raise ResourceNotFound("No data found")
            workspace = self.workspaces.first_for_organization(org_ids[0])
            if workspace is None:
                raise ResourceNotFound("No data found")

            profile = self.data.profile_for_workspace(workspace.id)
            personas = self.data.personas_for_workspace(workspace.id)
            channels = self.data.active_channels_for_workspace(workspace.id)
            contents = self.data.demo_contents_for_workspace(workspace.id)

            return {
                "user_id": str(user_id),
                "workspace": {
                    "id": str(workspace.id),
                    "name": workspace.name,
                    "industry": workspace.industry,
                    "timezone": workspace.timezone,
                    "logo_url": workspace.logo_url,
                    "site_url": workspace.site_url,
                    "instagram_url": workspace.instagram_url,
                    "onboarding_step": workspace.onboarding_step,
                    "created_at": workspace.created_at.isoformat(),
                },
                "brand_profile": {
                    "voice_tones": profile.voice_tones,
                    "color_palette": profile.color_palette,
                    "visual_style": profile.visual_style,
                    "approved_vocabulary": profile.approved_vocabulary,
                    "forbidden_terms": profile.forbidden_terms,
                    "positioning": profile.positioning,
                }
                if profile
                else None,
                "personas": [
                    {
                        "id": str(p.id),
                        "name": p.name,
                        "description": p.description,
                        "age_range": p.age_range,
                        "preferred_channels": p.preferred_channels,
                        "pain_points": p.pain_points,
                    }
                    for p in personas
                ],
                "connected_channels": [c.platform for c in channels],
                "demo_content": [
                    {"id": str(c.id), "content_type": c.content_type, "body": c.body, "status": c.status}
                    for c in contents
                ],
            }
