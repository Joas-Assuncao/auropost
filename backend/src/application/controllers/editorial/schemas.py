from __future__ import annotations

from pydantic import BaseModel, Field


class WorkspaceParams(BaseModel):
    workspace_id: str


class PlanParams(BaseModel):
    plan_id: str


class ItemParams(BaseModel):
    item_id: str


class RejectItemBody(BaseModel):
    rejected_parts: list[str]
    revision_note: str | None = None


class ReplanBody(BaseModel):
    feedback: str = Field(min_length=1, max_length=1000)
