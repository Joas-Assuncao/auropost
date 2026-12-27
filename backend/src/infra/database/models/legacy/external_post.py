import uuid
from datetime import datetime

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infra.database.models.legacy.base import Base


class ExternalPostCollectionStatus(str):
    ok = "ok"
    partial = "partial"
    unsupported = "unsupported"
    error = "error"


class ExternalPost(Base):
    """Post publicado fora do Auropost (importado da Graph API), nunca associado
    a `Content`/`ContentPublication` — o histórico prévio do perfil não passou
    pela ferramenta.
    """

    __tablename__ = "external_posts"
    __table_args__ = (UniqueConstraint("social_account_id", "external_post_id"),)

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    workspace_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False
    )
    social_account_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("social_accounts.id", ondelete="CASCADE"), nullable=False
    )
    platform: Mapped[str] = mapped_column(String(50), nullable=False)
    external_post_id: Mapped[str] = mapped_column(String, nullable=False)
    permalink: Mapped[str | None] = mapped_column(Text, nullable=True)
    media_type: Mapped[str | None] = mapped_column(String(30), nullable=True)
    caption: Mapped[str | None] = mapped_column(Text, nullable=True)
    posted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    imported_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    workspace: Mapped["Workspace"] = relationship()  # noqa: F821
    social_account: Mapped["SocialAccount"] = relationship()  # noqa: F821
    metric_snapshot: Mapped["ExternalPostMetricSnapshot"] = relationship(  # noqa: F821
        back_populates="external_post", uselist=False
    )


class ExternalPostMetricSnapshot(Base):
    """Snapshot único (1:1) de métricas de um `ExternalPost`.

    Ao contrário de `PublicationMetricSnapshot` (uma linha por janela d1/d7/d30),
    posts externos não têm data de publicação conhecida pelo Auropost — não faz
    sentido medir "janelas relativas ao publish", então mantemos uma única
    linha por post, sobrescrita a cada refresh mensal.
    """

    __tablename__ = "external_post_metric_snapshots"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    external_post_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("external_posts.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    workspace_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False
    )
    reach: Mapped[int | None] = mapped_column(Integer, nullable=True)
    views: Mapped[int | None] = mapped_column(Integer, nullable=True)
    likes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    comments: Mapped[int | None] = mapped_column(Integer, nullable=True)
    saves: Mapped[int | None] = mapped_column(Integer, nullable=True)
    shares: Mapped[int | None] = mapped_column(Integer, nullable=True)
    total_interactions: Mapped[int | None] = mapped_column(Integer, nullable=True)
    engagement_rate: Mapped[float | None] = mapped_column(Numeric(6, 4), nullable=True)
    raw_payload: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    collection_status: Mapped[str] = mapped_column(
        String(20), nullable=False, default=ExternalPostCollectionStatus.ok
    )
    error_code: Mapped[str | None] = mapped_column(String(50), nullable=True)
    collected_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    external_post: Mapped["ExternalPost"] = relationship(back_populates="metric_snapshot")
    workspace: Mapped["Workspace"] = relationship()  # noqa: F821
