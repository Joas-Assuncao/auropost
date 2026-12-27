import pytest

from src.application.services.content.formats import (
    FORMAT_SPECS,
    can_publish_to,
    is_textual,
    needs_images,
    spec_for,
)
from src.infra.database.models.legacy.content import ContentMedium, ContentType


class TestFormatSpecsCompleteness:
    @pytest.mark.parametrize("content_type", list(ContentType))
    def test_every_content_type_has_a_format_spec(self, content_type):
        assert spec_for(content_type) is not None
        assert content_type in FORMAT_SPECS


class TestSpecFor:
    def test_single_is_visual_and_needs_images(self):
        spec = spec_for(ContentType.single)
        assert spec.medium == ContentMedium.visual
        assert spec.needs_images is True

    def test_carousel_is_visual_and_needs_images(self):
        spec = spec_for(ContentType.carousel)
        assert spec.medium == ContentMedium.visual
        assert spec.needs_images is True

    def test_raises_for_unknown_content_type(self):
        with pytest.raises(ValueError):
            spec_for("unknown_format")


class TestIsTextual:
    def test_single_is_not_textual(self):
        assert is_textual(ContentType.single) is False

    def test_carousel_is_not_textual(self):
        assert is_textual(ContentType.carousel) is False


class TestNeedsImages:
    def test_single_needs_images(self):
        assert needs_images(ContentType.single) is True

    def test_carousel_needs_images(self):
        assert needs_images(ContentType.carousel) is True


class TestCanPublishTo:
    @pytest.mark.parametrize("platform", ["instagram", "facebook", "linkedin"])
    def test_single_can_publish_to_supported_platforms(self, platform):
        assert can_publish_to(ContentType.single, platform) is True

    @pytest.mark.parametrize("platform", ["instagram", "facebook", "linkedin"])
    def test_carousel_can_publish_to_supported_platforms(self, platform):
        assert can_publish_to(ContentType.carousel, platform) is True

    def test_single_cannot_publish_to_unsupported_platform(self):
        assert can_publish_to(ContentType.single, "twitter") is False

    def test_single_cannot_publish_to_unknown_platform(self):
        assert can_publish_to(ContentType.single, "not_a_real_platform") is False
