"""OnboardingRepository — Workspace/OnboardingProfile/Persona/DemoContent/SocialAccount do fluxo de onboarding."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from sqlalchemy import desc
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from src.application.contracts.repository import Repository
from src.infra.database.models.legacy.organization import (
    DemoContent,
    OnboardingProfile,
    Persona,
    Workspace,
)
from src.infra.database.models.legacy.social import SocialAccount
from src.infra.database.models.legacy.user import OrganizationUser, User
from src.kernel.di.injectable import injectable


@injectable
class OnboardingRepository(Repository):
    def __init__(self, session: Session) -> None:
        self.session = session

    # -- usuário / workspace ---------------------------------------------------
    def find_user_id_by_email(self, email: str) -> uuid.UUID | None:
        user = self.session.query(User).filter(User.email == email).one_or_none()
        return user.id if user else None

    def first_membership(self, user_id: uuid.UUID) -> OrganizationUser | None:
        return self.session.query(OrganizationUser).filter(OrganizationUser.user_id == user_id).first()

    def latest_workspace(self, organization_id: uuid.UUID) -> Workspace | None:
        return (
            self.session.query(Workspace)
            .filter(Workspace.organization_id == organization_id, Workspace.deleted_at.is_(None))
            .order_by(desc(Workspace.created_at))
            .first()
        )

    def provision_workspace(self, organization_id: uuid.UUID, name: str) -> Workspace:
        workspace = Workspace(organization_id=organization_id, name=name, industry="unknown", onboarding_step=0)
        self.session.add(workspace)
        self.session.flush()
        self.session.add(OnboardingProfile(workspace_id=workspace.id, analysis_status="pending"))
        self.session.flush()
        return workspace

    def lock_workspace(self, workspace_id: uuid.UUID) -> None:
        self.session.query(Workspace).filter(Workspace.id == workspace_id).with_for_update().first()

    # -- profile ---------------------------------------------------------------
    def get_profile(self, workspace_id: uuid.UUID) -> OnboardingProfile | None:
        return (
            self.session.query(OnboardingProfile).filter(OnboardingProfile.workspace_id == workspace_id).one_or_none()
        )

    def get_or_create_profile(self, workspace_id: uuid.UUID, default_analysis_status: str = "pending") -> OnboardingProfile:
        existing = self.get_profile(workspace_id)
        if existing is not None:
            return existing
        profile = OnboardingProfile(workspace_id=workspace_id, analysis_status=default_analysis_status)
        self.session.add(profile)
        try:
            self.session.flush()
        except IntegrityError:
            self.session.rollback()
            return self.session.query(OnboardingProfile).filter(OnboardingProfile.workspace_id == workspace_id).one()
        return profile

    # -- personas --------------------------------------------------------------
    def list_personas(self, workspace_id: uuid.UUID) -> list[Persona]:
        return self.session.query(Persona).filter(Persona.workspace_id == workspace_id).all()

    def find_persona(self, workspace_id: uuid.UUID, persona_id: uuid.UUID) -> Persona | None:
        return (
            self.session.query(Persona)
            .filter(Persona.id == persona_id, Persona.workspace_id == workspace_id)
            .one_or_none()
        )

    def add_persona(self, persona: Persona) -> Persona:
        self.session.add(persona)
        return persona

    def delete_persona(self, persona: Persona) -> None:
        self.session.delete(persona)

    def flush(self) -> None:
        self.session.flush()

    def refresh(self, instance) -> None:
        self.session.flush()
        self.session.refresh(instance)

    # -- canais sociais --------------------------------------------------------
    def list_social_accounts(self, workspace_id: uuid.UUID) -> list[SocialAccount]:
        return (
            self.session.query(SocialAccount)
            .filter(SocialAccount.workspace_id == workspace_id, SocialAccount.deleted_at.is_(None))
            .all()
        )

    def disconnect_social_account(self, workspace_id: uuid.UUID, platform: str) -> bool:
        account = (
            self.session.query(SocialAccount)
            .filter(
                SocialAccount.workspace_id == workspace_id,
                SocialAccount.platform == platform,
                SocialAccount.deleted_at.is_(None),
            )
            .first()
        )
        if account is None:
            return False
        account.deleted_at = datetime.now(UTC)
        return True

    # -- demo content ----------------------------------------------------------
    def list_demo_contents(self, workspace_id: uuid.UUID) -> list[DemoContent]:
        return self.session.query(DemoContent).filter(DemoContent.workspace_id == workspace_id).all()

    def delete_demo_contents(self, workspace_id: uuid.UUID) -> None:
        self.session.query(DemoContent).filter(DemoContent.workspace_id == workspace_id).delete(
            synchronize_session=False
        )
        self.session.flush()

    def find_demo_content(self, workspace_id: uuid.UUID, content_id: uuid.UUID) -> DemoContent | None:
        return (
            self.session.query(DemoContent)
            .filter(DemoContent.id == content_id, DemoContent.workspace_id == workspace_id)
            .one_or_none()
        )

    def add_demo_content(self, demo: DemoContent) -> None:
        self.session.add(demo)
