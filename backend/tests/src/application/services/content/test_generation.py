import uuid
from unittest.mock import MagicMock, patch

from src.application.services.content.generation import load_generation_context


class TestLoadGenerationContext:
    def _make_session(self, profile, workspace, content):
        session = MagicMock()

        def query_side_effect(model):
            query = MagicMock()
            if model.__name__ == "OnboardingProfile":
                query.filter.return_value.first.return_value = profile
            elif model.__name__ == "Workspace":
                query.filter.return_value.first.return_value = workspace
            elif model.__name__ == "Content":
                query.filter.return_value.first.return_value = content
            return query

        session.query.side_effect = query_side_effect
        return session

    def _make_profile(self):
        profile = MagicMock()
        profile.visual_identity = "Already defined"
        profile.business_description = "A pet shop"
        profile.products_services = None
        profile.positioning = None
        profile.anchor_status = None
        profile.anchor_description = None
        profile.logo_status = None
        profile.logo_description = None
        return profile

    def test_populates_performance_when_digest_available(self):
        workspace_id = uuid.uuid4()
        content_id = uuid.uuid4()
        profile = self._make_profile()
        workspace = MagicMock()
        content = MagicMock()
        session = self._make_session(profile, workspace, content)
        provider = MagicMock()
        performance = {"sample_size": 8, "lookback_days": 60}

        with patch("src.application.services.content.generation.get_recent_brand_history", return_value=[]), \
             patch("src.application.services.content.generation.build_performance_context", return_value=performance):
            ctx = load_generation_context(session, workspace_id, content_id, provider)

        assert ctx is not None
        assert ctx.performance == performance

    def test_performance_is_none_when_no_metrics(self):
        workspace_id = uuid.uuid4()
        content_id = uuid.uuid4()
        profile = self._make_profile()
        workspace = MagicMock()
        content = MagicMock()
        session = self._make_session(profile, workspace, content)
        provider = MagicMock()

        with patch("src.application.services.content.generation.get_recent_brand_history", return_value=[]), \
             patch("src.application.services.content.generation.build_performance_context", return_value=None):
            ctx = load_generation_context(session, workspace_id, content_id, provider)

        assert ctx is not None
        assert ctx.performance is None

    def test_returns_none_when_profile_missing(self):
        workspace_id = uuid.uuid4()
        content_id = uuid.uuid4()
        workspace = MagicMock()
        content = MagicMock()
        session = self._make_session(None, workspace, content)
        provider = MagicMock()

        result = load_generation_context(session, workspace_id, content_id, provider)

        assert result is None
