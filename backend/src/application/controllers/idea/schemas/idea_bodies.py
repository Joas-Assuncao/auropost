from __future__ import annotations

from pydantic import BaseModel, Field

from src.infra.database.models.legacy.idea import IdeaPriority, IdeaStatus


class CreateIdeaBody(BaseModel):
    workspace_id: str
    title: str
    description: str
    priority: IdeaPriority = IdeaPriority.medium
    channel_suggestions: list[str] = Field(default_factory=list)
    reference_url: str | None = None


class UpdateIdeaBody(BaseModel):
    title: str | None = None
    description: str | None = None
    priority: IdeaPriority | None = None
    channel_suggestions: list[str] | None = None
    reference_url: str | None = None


class UpdateIdeaStatusBody(BaseModel):
    status: IdeaStatus


class ReferenceUploadUrlBody(BaseModel):
    file_name: str
    file_type: str
    file_size: int
