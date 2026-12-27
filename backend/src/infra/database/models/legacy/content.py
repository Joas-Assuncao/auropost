import enum
import uuid
from datetime import datetime

from sqlalchemy import JSON, Boolean, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infra.database.models.legacy.base import Base
from src.infra.database.types import Vector


class ContentStatus(str, enum.Enum):
    concept = "concept"
    generating = "generating"
    failed = "failed"
    draft = "draft"
    review = "review"
    approved = "approved"
    ready = "ready"
    archived = "archived"


class ContentType(str, enum.Enum):
    single = "single"
    carousel = "carousel"
    blog_article = "blog_article"
    email_campaign = "email_campaign"
    video_script = "video_script"


class ContentMedium(str, enum.Enum):
    """Natureza da mídia de um ContentType — determina se o pipeline de
    geração precisa despachar o worker de imagens."""

    visual = "visual"
    textual = "textual"
    hybrid = "hybrid"


class PublicationStatus(str, enum.Enum):
    pending_approval = "pending_approval"
    scheduled = "scheduled"
    publishing = "publishing"
    published = "published"
    failed = "failed"
    canceled = "canceled"


class Content(Base):
    __tablename__ = "contents"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    workspace_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str] = mapped_column(String, nullable=False)
    caption: Mapped[str] = mapped_column(Text, nullable=False, default="")
    status: Mapped[str] = mapped_column(String(50), nullable=False, default=ContentStatus.draft)
    # tipo de conteúdo: single (imagem única) | carousel (múltiplos slides ordenados)
    content_type: Mapped[str] = mapped_column(String(20), nullable=False, default=ContentType.single)
    # nº de slides quando content_type == carousel
    slide_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    # embedding do caption final para busca semântica de conteúdo similar
    caption_embedding: Mapped[list[float] | None] = mapped_column(Vector(1536), nullable=True)
    # embedding de concept+scene_description para detectar posts com tema visualmente similar
    concept_embedding: Mapped[list[float] | None] = mapped_column(Vector(1536), nullable=True)
    # conceito criativo gerado pela IA (usado no histórico para prevenir repetição)
    concept: Mapped[str | None] = mapped_column(Text, nullable=True)
    # formato visual escolhido pela IA: editorial_photo | typographic_design | mixed_media
    visual_format: Mapped[str | None] = mapped_column(String(30), nullable=True)
    # intenção do post escolhida pela IA: educational | authority | problem-solution | awareness | offer
    post_type: Mapped[str | None] = mapped_column(String(30), nullable=True)
    # briefing criativo montado pelo worker (scene_description + design_direction assembléd)
    # persistido para permitir regeneração granular sem re-chamar toda a pipeline
    creative_brief: Mapped[str | None] = mapped_column(Text, nullable=True)
    # payload de despacho do worker de imagens (slides do carrossel ou image_prompt/n do single)
    # persistido para permitir retry resumível a partir da slide que falhou
    generation_payload: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    # corpo longo em Markdown para formatos textuais (artigo, e-mail, roteiro);
    # `caption` continua sendo o texto social curto
    body: Mapped[str | None] = mapped_column(Text, nullable=True)
    # payload estruturado específico por formato (meta_description, slug, subject,
    # preheader, beats do roteiro, keywords, etc.)
    doc_metadata: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    # código de erro estável (shared/errors/codes.py) gravado quando status vira 'failed'
    failure_code: Mapped[str | None] = mapped_column(String(50), nullable=True)
    # texto original digitado pelo usuário (campo `topic` do request de geração),
    # persistido para auditoria e reuso — não confundir com `concept` (gerado pela IA)
    user_prompt: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    workspace: Mapped["Workspace"] = relationship(  # noqa: F821
        back_populates="contents"
    )
    creator: Mapped["User"] = relationship(  # noqa: F821
        back_populates="created_contents", foreign_keys=[created_by]
    )
    versions: Mapped[list["ContentVersion"]] = relationship(
        back_populates="content", cascade="all, delete-orphan"
    )
    images: Mapped[list["ContentImage"]] = relationship(
        back_populates="content", cascade="all, delete-orphan"
    )
    publications: Mapped[list["ContentPublication"]] = relationship(
        back_populates="content", cascade="all, delete-orphan"
    )


class ContentVersion(Base):
    __tablename__ = "content_versions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    content_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("contents.id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str] = mapped_column(String, nullable=False)
    caption: Mapped[str] = mapped_column(Text, nullable=False, default="")
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    content: Mapped["Content"] = relationship(back_populates="versions")


class ContentImage(Base):
    __tablename__ = "content_images"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    content_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("contents.id", ondelete="CASCADE"), nullable=False
    )
    image_url: Mapped[str] = mapped_column(Text, nullable=False)
    generation_prompt: Mapped[str] = mapped_column(Text, nullable=False, default="")
    model: Mapped[str] = mapped_column(String, nullable=False, default="")
    selected: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    # posição do slide no carrossel (0 para conteúdo single)
    slide_index: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    # headline/overlay text daquele slide (carrossel com texto)
    slide_text: Mapped[str | None] = mapped_column(Text, nullable=True)

    content: Mapped["Content"] = relationship(back_populates="images")
    variants: Mapped[list["ContentImageVariant"]] = relationship(
        back_populates="content_image", cascade="all, delete-orphan"
    )


class ContentImageVariantMethod(str, enum.Enum):
    smartcrop = "smartcrop"
    outpaint = "outpaint"
    manual = "manual"


class ContentImageVariant(Base):
    __tablename__ = "content_image_variants"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    content_image_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("content_images.id", ondelete="CASCADE"), nullable=False
    )
    platform: Mapped[str] = mapped_column(String(50), nullable=False)
    image_url: Mapped[str] = mapped_column(Text, nullable=False)
    method: Mapped[str] = mapped_column(String(20), nullable=False)
    crop_box: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    # modelo de IA usado quando method='outpaint' (NULL para smartcrop/manual,
    # que não chamam modelo de imagem) — permite auditar custo por variante
    model: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    content_image: Mapped["ContentImage"] = relationship(back_populates="variants")


class ContentPublication(Base):
    __tablename__ = "content_publications"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    content_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("contents.id", ondelete="CASCADE"), nullable=False
    )
    social_account_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("social_accounts.id", ondelete="RESTRICT"), nullable=True
    )
    platform: Mapped[str] = mapped_column(String(50), nullable=False, default="")
    scheduled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    external_post_id: Mapped[str | None] = mapped_column(String, nullable=True)
    status: Mapped[str] = mapped_column(
        String(50), nullable=False, default=PublicationStatus.pending_approval
    )
    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, onupdate=func.now(), server_default=func.now()
    )

    content: Mapped["Content"] = relationship(back_populates="publications")
    social_account: Mapped["SocialAccount | None"] = relationship(  # noqa: F821
        back_populates="publications"
    )
    approvers: Mapped[list["ContentApprover"]] = relationship(
        back_populates="publication", cascade="all, delete-orphan"
    )
    approval_events: Mapped[list["ApprovalEvent"]] = relationship(
        back_populates="publication", cascade="all, delete-orphan"
    )
    external_links: Mapped[list["ExternalApprovalLink"]] = relationship(
        back_populates="publication", cascade="all, delete-orphan"
    )


class ContentApprover(Base):
    """Aprovadores designados para uma publication.

    O campo `position` está reservado para futura cadeia sequencial.
    Hoje todos os approvers têm position=0 (aprovação simples/paralela).
    Para ativar sequencial: preencher position e avançar somente após
    todos da posição atual aprovarem.
    """

    __tablename__ = "content_approvers"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    publication_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("content_publications.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    position: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    assigned_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    assigned_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    publication: Mapped["ContentPublication"] = relationship(back_populates="approvers")
    user: Mapped["User"] = relationship(foreign_keys=[user_id])  # noqa: F821
    assigner: Mapped["User"] = relationship(foreign_keys=[assigned_by])  # noqa: F821


class ApprovalEvent(Base):
    __tablename__ = "approval_events"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    publication_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("content_publications.id", ondelete="CASCADE"), nullable=False
    )
    actor_type: Mapped[str] = mapped_column(String(50), nullable=False)
    actor_user_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    actor_external_email: Mapped[str | None] = mapped_column(String, nullable=True)
    actor_external_name: Mapped[str | None] = mapped_column(String, nullable=True)
    event_type: Mapped[str] = mapped_column(String(50), nullable=False)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    publication: Mapped["ContentPublication"] = relationship(back_populates="approval_events")
    actor_user: Mapped["User | None"] = relationship(foreign_keys=[actor_user_id])  # noqa: F821


class ExternalApprovalLink(Base):
    __tablename__ = "external_approval_links"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    publication_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("content_publications.id", ondelete="CASCADE"), nullable=False
    )
    token_hash: Mapped[str] = mapped_column(String(64), nullable=False, unique=True, index=True)
    created_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    client_email: Mapped[str | None] = mapped_column(String, nullable=True)
    client_name: Mapped[str | None] = mapped_column(String, nullable=True)
    last_accessed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    publication: Mapped["ContentPublication"] = relationship(back_populates="external_links")
    creator: Mapped["User"] = relationship(foreign_keys=[created_by])  # noqa: F821
