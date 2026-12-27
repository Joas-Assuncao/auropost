from unittest.mock import MagicMock, patch

import pytest


class TestGetAiProvider:
    def test_returns_openai_provider_when_LLM_TEXT_PROVIDER_is_openai(self, monkeypatch):
        # Arrange
        monkeypatch.setenv("LLM_TEXT_PROVIDER", "openai")

        mock_client = MagicMock()
        with patch("src.infra.gateways.ai.openai_provider._get_client", return_value=mock_client):
            from src.infra.gateways.ai.factory import get_ai_provider
            from src.infra.gateways.ai.openai_provider import OpenAIProvider

            # Act
            provider = get_ai_provider()

        # Assert
        assert isinstance(provider, OpenAIProvider)

    def test_raises_value_error_for_unknown_provider(self, monkeypatch):
        # Arrange
        monkeypatch.setenv("LLM_TEXT_PROVIDER", "anthropic")

        from src.infra.gateways.ai.factory import get_ai_provider

        # Act & Assert
        with pytest.raises(ValueError, match="Unknown LLM_TEXT_PROVIDER: 'anthropic'"):
            get_ai_provider()
