"""UserDataRepository — leitura agregada e soft-delete p/ LGPD (export/delete)."""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy.orm import Session

from src.application.contracts.repository import Repository
from src.infra.database.models.legacy.organization import (
    DemoContent,
    OnboardingProfile,
    Persona,
    Workspace,
)
from src.infra.database.models.legacy.social import SocialAccount
from src.kernel.di.injectable import injectable


@injectable
class UserDataRepository(Repository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def profile_for_workspace(self, workspace_id: uuid.UUID) -> OnboardingProfile | None:
        return (
            self.session.query(OnboardingProfile)
            .filter(OnboardingProfile.workspace_id == workspace_id)
            .one_or_none()
        )

    def personas_for_workspace(self, workspace_id: uuid.UUID) -> list[Persona]:
        return self.session.query(Persona).filter(Persona.workspace_id == workspace_id).all()

    def active_channels_for_workspace(self, workspace_id: uuid.UUID) -> list[SocialAccount]:
        return (
            self.session.query(SocialAccount)
            .filter(SocialAccount.workspace_id == workspace_id, SocialAccount.deleted_at.is_(None))
            .all()
        )

    def demo_contents_for_workspace(self, workspace_id: uuid.UUID) -> list[DemoContent]:
        return self.session.query(DemoContent).filter(DemoContent.workspace_id == workspace_id).all()

    def soft_delete_workspace(self, workspace: Workspace, at: datetime) -> None:
        workspace.deleted_at = at
