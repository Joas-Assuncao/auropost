from __future__ import annotations

from src.infra.gateways.ai.prompts import (
    build_carousel_prompt,
    build_content_prompt,
    build_editorial_plan_prompt,
)

_PERFORMANCE = {
    "sample_size": 8,
    "lookback_days": 60,
    "avg_engagement_rate": 0.045,
    "avg_reach": 1200.0,
    "top_performers": [
        {"concept": "Behind the scenes", "visual_format": "editorial_photo", "post_type": "authority", "engagement_rate": 0.08, "reach": 2000},
    ],
    "bottom_performers": [
        {"concept": "Generic tip", "visual_format": "typographic_design", "post_type": "educational", "engagement_rate": 0.01, "reach": 300},
    ],
    "by_visual_format": {"editorial_photo": {"n": 5, "avg_er": 0.06}},
    "by_post_type": {"authority": {"n": 3, "avg_er": 0.07}},
    "by_weekday": {"Tuesday": 0.055},
}

_CONTENT_BASE_KWARGS = dict(
    topic="Dia dos pets",
    industry="pet shop",
    positioning="Premium pet care",
    voice_tones=["friendly"],
    visual_style="editorial_photo",
)

_CAROUSEL_BASE_KWARGS = dict(
    topic="Dia dos pets",
    industry="pet shop",
    slide_count=5,
    positioning="Premium pet care",
    voice_tones=["friendly"],
    visual_style="editorial_photo",
)


def test_content_prompt_without_performance_omits_block():
    prompt = build_content_prompt(**_CONTENT_BASE_KWARGS)

    assert "Performance of recent posts" not in prompt


def test_content_prompt_includes_performance_block_when_provided():
    prompt = build_content_prompt(**_CONTENT_BASE_KWARGS, performance=_PERFORMANCE)

    assert "Performance of recent posts (last 60 days, 8 posts measured)" in prompt
    assert "Behind the scenes" in prompt


def test_carousel_prompt_without_performance_omits_block():
    prompt = build_carousel_prompt(**_CAROUSEL_BASE_KWARGS)

    assert "Performance of recent posts" not in prompt


def test_carousel_prompt_includes_performance_block_when_provided():
    prompt = build_carousel_prompt(**_CAROUSEL_BASE_KWARGS, performance=_PERFORMANCE)

    assert "Performance of recent posts (last 60 days, 8 posts measured)" in prompt
    assert "Behind the scenes" in prompt


_BASE_KWARGS = dict(
    industry="pet shop",
    positioning="Premium pet care",
    voice_tones=["friendly"],
    visual_style="editorial_photo",
    approved_vocabulary=["pet", "care"],
    forbidden_terms=["cheap"],
    visual_identity="Warm, natural light",
    period_start="2026-09-01",
    period_end="2026-09-30",
    max_posts=12,
)


def test_prompt_without_performance_matches_baseline_shape():
    prompt = build_editorial_plan_prompt(**_BASE_KWARGS)

    assert "Performance of recent posts" not in prompt
    assert "Plan a complete editorial calendar" in prompt
    assert "Return exactly 12 items" in prompt


def test_prompt_is_byte_identical_regardless_of_explicit_none_performance():
    with_default = build_editorial_plan_prompt(**_BASE_KWARGS)
    with_explicit_none = build_editorial_plan_prompt(**_BASE_KWARGS, performance=None)

    assert with_default == with_explicit_none


def test_prompt_includes_performance_block_when_provided():
    performance = {
        "sample_size": 8,
        "lookback_days": 60,
        "avg_engagement_rate": 0.045,
        "avg_reach": 1200.0,
        "top_performers": [
            {"concept": "Behind the scenes", "visual_format": "editorial_photo", "post_type": "authority", "engagement_rate": 0.08, "reach": 2000},
        ],
        "bottom_performers": [
            {"concept": "Generic tip", "visual_format": "typographic_design", "post_type": "educational", "engagement_rate": 0.01, "reach": 300},
        ],
        "by_visual_format": {"editorial_photo": {"n": 5, "avg_er": 0.06}},
        "by_post_type": {"authority": {"n": 3, "avg_er": 0.07}},
        "by_weekday": {"Tuesday": 0.055},
    }

    prompt = build_editorial_plan_prompt(**_BASE_KWARGS, performance=performance)

    assert "Performance of recent posts (last 60 days, 8 posts measured)" in prompt
    assert "Behind the scenes" in prompt
    assert "Generic tip" in prompt
    assert "editorial_photo (avg ER 6.0%, n=5)" in prompt
