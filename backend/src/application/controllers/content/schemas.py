"""Schemas Pydantic do domínio content (validações do legacy preservadas)."""

from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel, Field, field_validator, model_validator

_VALID_CONTENT_TYPES = ("single", "carousel", "blog_article", "email_campaign", "video_script")
_VALID_WORD_COUNTS = (600, 1200, 2000)
_VALID_EMAIL_OBJECTIVES = ("promotion", "newsletter", "nurture", "reengagement")
_VALID_DURATIONS_S = (15, 30, 60)


class ContentGenerateBody(BaseModel):
    workspace_id: UUID
    topic: str
    content_type: str = "single"
    slide_count: int | None = None
    with_text: bool = True
    target_keywords: list[str] | None = None
    word_count: int | None = None
    objective: str | None = None
    include_hero_image: bool = False
    duration_s: int | None = None
    storyboard: bool = False
    image_model: str | None = None

    @field_validator("topic")
    @classmethod
    def topic_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("topic must not be empty")
        return v

    @field_validator("content_type")
    @classmethod
    def content_type_valid(cls, v: str) -> str:
        if v not in _VALID_CONTENT_TYPES:
            raise ValueError(f"content_type must be one of {_VALID_CONTENT_TYPES}")
        return v

    @model_validator(mode="after")
    def slide_count_required_for_carousel(self) -> ContentGenerateBody:
        if self.content_type == "carousel":
            if self.slide_count is None:
                self.slide_count = 5
            if not (3 <= self.slide_count <= 7):
                raise ValueError("slide_count must be between 3 and 7")
        else:
            self.slide_count = None
        return self

    @model_validator(mode="after")
    def word_count_valid_for_blog_article(self) -> ContentGenerateBody:
        if self.content_type == "blog_article":
            if self.word_count is None:
                self.word_count = 1200
            if self.word_count not in _VALID_WORD_COUNTS:
                raise ValueError(f"word_count must be one of {_VALID_WORD_COUNTS}")
        else:
            self.word_count = None
            self.target_keywords = None
        return self

    @model_validator(mode="after")
    def objective_valid_for_email_campaign(self) -> ContentGenerateBody:
        if self.content_type == "email_campaign":
            if self.objective is None:
                self.objective = "newsletter"
            if self.objective not in _VALID_EMAIL_OBJECTIVES:
                raise ValueError(f"objective must be one of {_VALID_EMAIL_OBJECTIVES}")
        else:
            self.objective = None
            self.include_hero_image = False
        return self

    @model_validator(mode="after")
    def duration_valid_for_video_script(self) -> ContentGenerateBody:
        if self.content_type == "video_script":
            if self.duration_s is None:
                self.duration_s = 30
            if self.duration_s not in _VALID_DURATIONS_S:
                raise ValueError(f"duration_s must be one of {_VALID_DURATIONS_S}")
        else:
            self.duration_s = None
            self.storyboard = False
        return self


class UpdateContentBody(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=500)
    caption: str | None = Field(default=None, max_length=10000)
    subject: str | None = Field(default=None, min_length=1, max_length=500)


class UpdateImagesBody(BaseModel):
    selected_ids: list[UUID]

    @field_validator("selected_ids")
    @classmethod
    def at_most_one(cls, v: list[UUID]) -> list[UUID]:
        if len(v) > 1:
            raise ValueError("Only one image can be selected at a time")
        return v


class RegenerateImagesBody(BaseModel):
    instructions: str | None = Field(default=None, max_length=500)
    image_model: str | None = None


class ImageVariantBody(BaseModel):
    platform: str
    crop_box: dict | None = None


class ListContentsQuery(BaseModel):
    limit: int = Field(default=50, ge=1, le=100)
    cursor: str | None = None


class ExportQuery(BaseModel):
    format: str
