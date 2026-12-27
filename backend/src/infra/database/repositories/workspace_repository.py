"""WorkspaceRepository — leitura de workspaces via SQLAlchemy."""

from __future__ import annotations

import uuid

from sqlalchemy.orm import Session

from src.application.contracts.repository import Repository
from src.infra.database.models.legacy.organization import OnboardingProfile, Workspace
from src.infra.database.models.legacy.user import OrganizationUser
from src.kernel.di.injectable import injectable


@injectable
class WorkspaceRepository(Repository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_by_user(self, user_id: uuid.UUID) -> list[Workspace]:
        org_ids = [
            m.organization_id
            for m in self.session.query(OrganizationUser)
            .filter(OrganizationUser.user_id == user_id)
            .all()
        ]
        if not org_ids:
            return []
        return (
            self.session.query(Workspace)
            .filter(
                Workspace.organization_id.in_(org_ids),
                Workspace.deleted_at.is_(None),
            )
            .all()
        )

    def find_by_id(self, workspace_id: uuid.UUID) -> Workspace | None:
        return (
            self.session.query(Workspace)
            .filter(Workspace.id == workspace_id, Workspace.deleted_at.is_(None))
            .first()
        )

    def first_for_organization(self, organization_id: uuid.UUID) -> Workspace | None:
        return (
            self.session.query(Workspace)
            .filter(Workspace.organization_id == organization_id, Workspace.deleted_at.is_(None))
            .first()
        )

    def create(self, organization_id: uuid.UUID, name: str, industry: str) -> Workspace:
        workspace = Workspace(
            organization_id=organization_id,
            name=name,
            industry=industry,
            onboarding_step=0,
        )
        self.session.add(workspace)
        self.session.flush()
        self.session.add(OnboardingProfile(workspace_id=workspace.id, analysis_status="pending"))
        return workspace

    def ensure_onboarding_profile(self, workspace: Workspace) -> OnboardingProfile:
        if workspace.onboarding_profile is None:
            profile = OnboardingProfile(workspace_id=workspace.id)
            self.session.add(profile)
            workspace.onboarding_profile = profile
        return workspace.onboarding_profile
