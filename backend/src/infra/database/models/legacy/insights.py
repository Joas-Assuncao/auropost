import uuid
from datetime import datetime

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infra.database.models.legacy.base import Base


class MetricWindow(str):
    d1 = "d1"
    d7 = "d7"
    d30 = "d30"


class MetricCollectionStatus(str):
    ok = "ok"
    partial = "partial"
    unsupported = "unsupported"
    error = "error"


class PublicationMetricSnapshot(Base):
    """Point-in-time snapshot of a publication's performance metrics.

    One row per (publication, window) — never mutated in place. Post
    engagement keeps moving for ~7 days after publish, so comparing two
    posts only makes sense at the same relative window (d1 vs d1, not
    d1 vs d30).
    """

    __tablename__ = "publication_metric_snapshots"
    __table_args__ = (UniqueConstraint("publication_id", "window_key"),)

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    publication_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("content_publications.id", ondelete="CASCADE"), nullable=False
    )
    workspace_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False
    )
    platform: Mapped[str] = mapped_column(String(50), nullable=False)
    window_key: Mapped[str] = mapped_column(String(10), nullable=False)
    collected_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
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
    collection_status: Mapped[str] = mapped_column(String(20), nullable=False, default=MetricCollectionStatus.ok)
    error_code: Mapped[str | None] = mapped_column(String(50), nullable=True)
    attempt_count: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    publication: Mapped["ContentPublication"] = relationship()  # noqa: F821
    workspace: Mapped["Workspace"] = relationship()  # noqa: F821
