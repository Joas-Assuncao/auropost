"""Schemas Pydantic do domínio onboarding (contratos do legacy)."""

from __future__ import annotations

from pydantic import BaseModel, Field


class Step1Body(BaseModel):
    name: str
    industry: str
    timezone: str
    logo_url: str | None = None
    site_url: str | None = None
    instagram_url: str | None = None
    description: str | None = None


class LogoUploadUrlBody(BaseModel):
    content_type: str
    workspace_id: str


class Step2Body(BaseModel):
    voice_tones: list[str] | None = None
    color_palette: list[str] | None = None
    visual_style: str | None = None
    approved_vocabulary: list[str] | None = None
    forbidden_terms: list[str] | None = None
    positioning: str | None = None
    business_description: str | None = None
    products_services: str | None = None
    logo_url: str | None = None
    advance_to: int = 2
    edited_fields: list[str] = Field(default_factory=list)


class PersonaCreateBody(BaseModel):
    name: str
    description: str | None = None
    age_range: str | None = None
    preferred_channels: list[str] = Field(default_factory=list)
    pain_points: list[str] = Field(default_factory=list)


class PersonaUpdateBody(BaseModel):
    name: str | None = None
    description: str | None = None
    age_range: str | None = None
    preferred_channels: list[str] | None = None
    pain_points: list[str] | None = None


class PersonaParams(BaseModel):
    persona_id: str


class PlatformParams(BaseModel):
    platform: str


class ContentParams(BaseModel):
    content_id: str
