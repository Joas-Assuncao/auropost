from src.infra.gateways.insights.factory import get_insights_provider


class TestGetInsightsProvider:
    def test_returns_instagram_provider_in_dev(self, monkeypatch):
        monkeypatch.setenv("STAGE", "dev")
        provider = get_insights_provider("instagram")
        assert provider is not None
        assert provider.platform == "instagram"

    def test_returns_none_for_instagram_outside_dev(self, monkeypatch):
        monkeypatch.setenv("STAGE", "prod")
        assert get_insights_provider("instagram") is None

    def test_returns_none_for_unknown_platform(self, monkeypatch):
        monkeypatch.setenv("STAGE", "dev")
        assert get_insights_provider("tiktok") is None
