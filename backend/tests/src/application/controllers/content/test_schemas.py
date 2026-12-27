from __future__ import annotations

import uuid

import pytest
from pydantic import ValidationError

from src.application.controllers.content.schemas import (
    ContentGenerateBody,
    UpdateImagesBody,
)

_WS = str(uuid.uuid4())


def _body(**overrides) -> ContentGenerateBody:
    return ContentGenerateBody(**{"workspace_id": _WS, "topic": "t", **overrides})


class TestContentGenerateBody:
    def test_rejects_empty_topic(self):
        with pytest.raises(ValidationError):
            _body(topic="   ")

    def test_rejects_unknown_content_type(self):
        with pytest.raises(ValidationError):
            _body(content_type="podcast")

    def test_carousel_defaults_slide_count_and_bounds(self):
        assert _body(content_type="carousel").slide_count == 5
        with pytest.raises(ValidationError):
            _body(content_type="carousel", slide_count=8)

    def test_single_clears_type_specific_fields(self):
        body = _body(slide_count=4, word_count=600, target_keywords=["k"], objective="promotion", include_hero_image=True, duration_s=15, storyboard=True)

        assert (body.slide_count, body.word_count, body.target_keywords) == (None, None, None)
        assert (body.objective, body.include_hero_image, body.duration_s, body.storyboard) == (None, False, None, False)

    def test_blog_article_defaults_and_validates_word_count(self):
        assert _body(content_type="blog_article", target_keywords=["a"]).word_count == 1200
        assert _body(content_type="blog_article", word_count=2000).word_count == 2000
        with pytest.raises(ValidationError):
            _body(content_type="blog_article", word_count=999)

    def test_email_campaign_defaults_and_validates_objective(self):
        assert _body(content_type="email_campaign", include_hero_image=True).objective == "newsletter"
        assert _body(content_type="email_campaign", objective="nurture").objective == "nurture"
        with pytest.raises(ValidationError):
            _body(content_type="email_campaign", objective="spam")

    def test_video_script_defaults_and_validates_duration(self):
        assert _body(content_type="video_script", storyboard=True).duration_s == 30
        assert _body(content_type="video_script", duration_s=60).storyboard is False
        with pytest.raises(ValidationError):
            _body(content_type="video_script", duration_s=45)


class TestUpdateImagesBody:
    def test_rejects_more_than_one_selected(self):
        with pytest.raises(ValidationError):
            UpdateImagesBody(selected_ids=[uuid.uuid4(), uuid.uuid4()])

    def test_accepts_empty_selection(self):
        assert UpdateImagesBody(selected_ids=[]).selected_ids == []
