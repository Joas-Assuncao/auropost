import uuid
from datetime import datetime

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infra.database.models.legacy.base import Base
from src.infra.database.types import Vector


class OrganizationInvite(Base):
    __tablename__ = "organization_invites"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False
    )
    email: Mapped[str] = mapped_column(String, nullable=False)
    role: Mapped[str] = mapped_column(String(50), nullable=False, default="manager")
    token_hash: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    accepted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class Organization(Base):
    __tablename__ = "organizations"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    memberships: Mapped[list["OrganizationUser"]] = relationship(  # noqa: F821
        back_populates="organization", cascade="all, delete-orphan"
    )
    workspaces: Mapped[list["Workspace"]] = relationship(
        back_populates="organization", cascade="all, delete-orphan"
    )
    subscriptions: Mapped[list["Subscription"]] = relationship(  # noqa: F821
        back_populates="organization"
    )
    usages: Mapped[list["Usage"]] = relationship(  # noqa: F821
        back_populates="organization", cascade="all, delete-orphan"
    )


class Workspace(Base):
    __tablename__ = "workspaces"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String, nullable=False)
    industry: Mapped[str] = mapped_column(String, nullable=False)
    logo_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    site_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    instagram_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    timezone: Mapped[str] = mapped_column(String(100), nullable=False, default="UTC")
    onboarding_step: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    onboarding_completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    # última vez que o alerta de fila editorial vazia foi enviado (throttle de 7 dias)
    queue_alert_sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    organization: Mapped["Organization"] = relationship(back_populates="workspaces")
    onboarding_profile: Mapped["OnboardingProfile | None"] = relationship(
        back_populates="workspace", uselist=False, cascade="all, delete-orphan"
    )
    personas: Mapped[list["Persona"]] = relationship(
        back_populates="workspace", cascade="all, delete-orphan"
    )
    demo_contents: Mapped[list["DemoContent"]] = relationship(
        back_populates="workspace", cascade="all, delete-orphan"
    )
    social_accounts: Mapped[list["SocialAccount"]] = relationship(  # noqa: F821
        back_populates="workspace", cascade="all, delete-orphan"
    )
    contents: Mapped[list["Content"]] = relationship(  # noqa: F821
        back_populates="workspace", cascade="all, delete-orphan"
    )


class OnboardingProfile(Base):
    __tablename__ = "onboarding_profiles"
    __table_args__ = (UniqueConstraint("workspace_id"),)

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    workspace_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False
    )
    # Brand DNA structured fields (Step 2)
    voice_tones: Mapped[list | None] = mapped_column(JSONB, nullable=True)  # list[str]
    color_palette: Mapped[list | None] = mapped_column(JSONB, nullable=True)  # list[str] hex, max 6
    visual_style: Mapped[str | None] = mapped_column(String(100), nullable=True)
    approved_vocabulary: Mapped[list | None] = mapped_column(JSONB, nullable=True)  # list[str]
    forbidden_terms: Mapped[list | None] = mapped_column(JSONB, nullable=True)  # list[str]
    positioning: Mapped[str | None] = mapped_column(Text, nullable=True)
    # Tracks which fields were AI-generated (dict[str, bool])
    ai_generated_fields: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    # Background analysis status: pending | running | done | failed
    analysis_status: Mapped[str] = mapped_column(String(20), nullable=False, default="pending")
    # Legacy fields kept for backward compatibility
    business_description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    products_services: Mapped[str] = mapped_column(Text, nullable=False, default="")
    competitors: Mapped[str] = mapped_column(Text, nullable=False, default="")
    # DNA visual derivado do onboarding, persistido e reutilizado em cada geração de conteúdo
    visual_identity: Mapped[str] = mapped_column(Text, nullable=False, default="", server_default="")
    # Preferência de formato visual: editorial_photo | typographic_design | mixed_media | auto
    visual_preference: Mapped[str] = mapped_column(String(30), nullable=False, default="auto", server_default="auto")
    # Âncora visual: imagem de referência enviada pelo usuário
    anchor_image_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    anchor_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    # pending | processing | done | failed
    anchor_status: Mapped[str] = mapped_column(String(20), nullable=False, default="pending", server_default="pending")
    # Logo visual description generated by AI vision (used in image prompts)
    logo_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    logo_status: Mapped[str] = mapped_column(String(20), nullable=False, default="pending", server_default="pending")
    # embedding gerado a partir de business_description + positioning
    embedding: Mapped[list[float] | None] = mapped_column(Vector(1536), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    workspace: Mapped["Workspace"] = relationship(back_populates="onboarding_profile")


class Persona(Base):
    __tablename__ = "personas"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    workspace_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    age_range: Mapped[str | None] = mapped_column(String(50), nullable=True)
    preferred_channels: Mapped[list | None] = mapped_column(JSONB, nullable=True)  # list[str]
    pain_points: Mapped[list | None] = mapped_column(JSONB, nullable=True)  # list[str]
    is_ai_generated: Mapped[bool] = mapped_column(nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    workspace: Mapped["Workspace"] = relationship(back_populates="personas")


class DemoContentType(str):
    feed = "feed"
    story = "story"
    copy = "copy"


class DemoContentStatus(str):
    draft = "draft"
    approved = "approved"
    regenerated = "regenerated"


class DemoContent(Base):
    __tablename__ = "demo_contents"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    workspace_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False
    )
    content_type: Mapped[str] = mapped_column(String(20), nullable=False)  # feed | story | copy
    body: Mapped[str] = mapped_column(Text, nullable=False, default="")
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="draft")
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    workspace: Mapped["Workspace"] = relationship(back_populates="demo_contents")
