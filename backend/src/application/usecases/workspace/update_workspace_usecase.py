"""UpdateWorkspaceUseCase — PATCH /workspaces/{workspaceId}."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from typing import Any

from src.application.services.authorization import (
    assert_workspace_access,
    require_user_id,
)
from src.application.usecases.workspace.create_workspace_usecase import WorkspaceSummary
from src.infra.database.repositories.workspace_repository import WorkspaceRepository
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.infra.gateways.jobs.base import WorkerKey
from src.kernel.di.injectable import injectable

_ONBOARDING_FIELDS = {
    "business_description",
    "products_services",
    "competitors",
    "visual_identity",
    "voice_tones",
    "color_palette",
    "visual_style",
    "approved_vocabulary",
    "forbidden_terms",
    "positioning",
}


@dataclass
class UpdateWorkspaceInput:
    workspace_id: str
    account_id: str
    changes: dict[str, Any]
    """Campos explicitamente enviados (exclude_unset)."""


@injectable
class UpdateWorkspaceUseCase:
    def __init__(self, workspace_repository: WorkspaceRepository, uow: UnitOfWork) -> None:
        self.repo = workspace_repository
        self.uow = uow

    def execute(self, input: UpdateWorkspaceInput) -> WorkspaceSummary:
        user_id = require_user_id(input.account_id)
        workspace_id = uuid.UUID(input.workspace_id)
        changes = dict(input.changes)
        new_logo_url = changes.pop("logo_url", None)

        with self.uow as session:
            workspace = assert_workspace_access(session, workspace_id, user_id)
            logo_changed = new_logo_url is not None and new_logo_url != workspace.logo_url

            for field, value in changes.items():
                if field not in _ONBOARDING_FIELDS:
                    setattr(workspace, field, value)
            if logo_changed:
                workspace.logo_url = new_logo_url

            onboarding_changes = {k: v for k, v in changes.items() if k in _ONBOARDING_FIELDS}
            if onboarding_changes or logo_changed:
                profile = self.repo.ensure_onboarding_profile(workspace)
                for field, value in onboarding_changes.items():
                    setattr(profile, field, value)
                if logo_changed:
                    profile.logo_status = "processing"

            session.flush()
            summary = WorkspaceSummary(
                id=workspace.id,
                name=workspace.name,
                industry=workspace.industry,
                organization_id=workspace.organization_id,
            )

        if logo_changed and new_logo_url:
            from src.infra.gateways.jobs.factory import (
                get_worker_dispatcher,  # noqa: PLC0415
            )

            get_worker_dispatcher().dispatch(
                WorkerKey.logo_describe, {"workspace_id": str(workspace_id), "logo_url": new_logo_url}
            )
        return summary
