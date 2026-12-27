from __future__ import annotations

from pydantic import BaseModel, Field


class CreateWorkspaceBody(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    industry: str = Field(min_length=1, max_length=80)


class UpdateWorkspaceBody(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    industry: str | None = Field(default=None, min_length=1, max_length=80)
    business_description: str | None = None
    products_services: str | None = None
    competitors: str | None = None
    visual_identity: str | None = None
    voice_tones: list[str] | None = None
    color_palette: list[str] | None = None
    visual_style: str | None = None
    approved_vocabulary: list[str] | None = None
    forbidden_terms: list[str] | None = None
    positioning: str | None = None
    logo_url: str | None = None
