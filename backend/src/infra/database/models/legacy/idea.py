from __future__ import annotations

import enum
import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import ARRAY, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infra.database.models.legacy.base import Base


class IdeaStatus(str, enum.Enum):
    suggested = "suggested"
    approved = "approved"
    in_calendar = "in_calendar"
    rejected = "rejected"
    archived = "archived"


class IdeaPriority(str, enum.Enum):
    low = "low"
    medium = "medium"
    high = "high"
    urgent = "urgent"


VALID_STATUS_TRANSITIONS: dict[IdeaStatus, list[IdeaStatus]] = {
    IdeaStatus.suggested: [IdeaStatus.approved, IdeaStatus.rejected],
    IdeaStatus.approved: [IdeaStatus.in_calendar, IdeaStatus.archived],
    IdeaStatus.rejected: [IdeaStatus.suggested],
    IdeaStatus.in_calendar: [],
    IdeaStatus.archived: [],
}


class Idea(Base):
    __tablename__ = "ideas"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    workspace_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False
    )
    created_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(
        String(50), nullable=False, default=IdeaStatus.suggested.value
    )
    priority: Mapped[str] = mapped_column(
        String(20), nullable=False, default=IdeaPriority.medium.value
    )
    channel_suggestions: Mapped[list[str] | None] = mapped_column(
        ARRAY(String), nullable=True
    )
    reference_url: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    reference_files: Mapped[list[IdeaReferenceFile]] = relationship(
        back_populates="idea", cascade="all, delete-orphan", lazy="select"
    )


class IdeaReferenceFile(Base):
    __tablename__ = "idea_reference_files"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    idea_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("ideas.id", ondelete="CASCADE"), nullable=False
    )
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_type: Mapped[str] = mapped_column(String(50), nullable=False)
    file_size: Mapped[int] = mapped_column(Integer, nullable=False)
    s3_key: Mapped[str] = mapped_column(String(1024), nullable=False, unique=True)
    s3_bucket: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    idea: Mapped[Idea] = relationship(back_populates="reference_files")
