import os
from unittest.mock import MagicMock, patch

from src.infra.gateways.image.gpt_provider import GptImageProvider


class TestGptImageProviderModelOverride:
    def test_explicit_model_wins_over_env_var(self):
        with patch("src.infra.gateways.image.gpt_provider._get_client", return_value=MagicMock()), \
             patch.dict(os.environ, {"GPT_IMAGE_MODEL": "gpt-image-1"}, clear=False):
            provider = GptImageProvider(model="gpt-image-2")

        assert provider._model == "gpt-image-2"

    def test_falls_back_to_env_var_when_no_model_given(self):
        with patch("src.infra.gateways.image.gpt_provider._get_client", return_value=MagicMock()), \
             patch.dict(os.environ, {"GPT_IMAGE_MODEL": "gpt-image-1"}, clear=False):
            provider = GptImageProvider()

        assert provider._model == "gpt-image-1"


class TestGptImageProviderSize:
    def test_defaults_to_portrait_size(self):
        with patch("src.infra.gateways.image.gpt_provider._get_client", return_value=MagicMock()), \
             patch.dict(os.environ, {}, clear=False):
            os.environ.pop("GPT_IMAGE_SIZE", None)
            provider = GptImageProvider()

        assert provider._size == "1024x1536"

    def test_generate_batch_forwards_configured_size(self):
        mock_client = MagicMock()
        mock_client.images.generate.return_value = MagicMock(data=[])

        with patch("src.infra.gateways.image.gpt_provider._get_client", return_value=mock_client), \
             patch.dict(os.environ, {"GPT_IMAGE_SIZE": "1024x1536"}, clear=False):
            provider = GptImageProvider()
            provider.generate_batch("prompt", 2)

        _, kwargs = mock_client.images.generate.call_args
        assert kwargs["size"] == "1024x1536"
