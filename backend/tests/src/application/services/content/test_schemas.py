from unittest.mock import MagicMock

import pytest

from src.application.services.content.schemas import cover_fields
from src.infra.database.models.legacy.content import ContentType


class TestCoverFields:
    def test_visual_content_type_yields_visual_medium(self):
        content = MagicMock(content_type=ContentType.single)

        fields = cover_fields(content)

        assert fields == {"content_type": ContentType.single, "medium": "visual"}

    def test_textual_content_type_yields_textual_medium(self):
        content = MagicMock(content_type=ContentType.blog_article)

        fields = cover_fields(content)

        assert fields == {"content_type": ContentType.blog_article, "medium": "textual"}

    def test_hybrid_content_type_yields_hybrid_medium(self):
        content = MagicMock(content_type=ContentType.video_script)

        fields = cover_fields(content)

        assert fields == {"content_type": ContentType.video_script, "medium": "hybrid"}

    def test_unknown_content_type_raises(self):
        content = MagicMock(content_type="not_a_real_type")

        with pytest.raises(ValueError):
            cover_fields(content)
