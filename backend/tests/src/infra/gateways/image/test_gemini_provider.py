import os
from unittest.mock import MagicMock, patch

import pytest

from src.infra.gateways.image.gemini_provider import GeminiProvider


def _make_part(data=b"img", mime="image/png"):
    part = MagicMock()
    part.inline_data.data = data
    part.inline_data.mime_type = mime
    return part


class TestGeminiProviderImport:
    def test_can_be_instantiated_without_module_not_found(self):
        # Regression: `google-genai` uma vez ficou de fora do layer/requirements
        # e só quebrava em runtime (import lazy dentro de __init__), nunca no CI.
        with patch("src.infra.gateways.image.gemini_provider.get_secret", return_value="key"):
            provider = GeminiProvider()

        assert provider._model == "gemini-2.5-flash-image"


class TestGeminiProviderAspectRatio:
    def test_defaults_to_portrait_4_5(self):
        with patch("src.infra.gateways.image.gemini_provider.get_secret", return_value="key"), \
             patch.dict(os.environ, {}, clear=False):
            os.environ.pop("GEMINI_IMAGE_ASPECT_RATIO", None)
            provider = GeminiProvider()

        assert provider._aspect_ratio == "4:5"

    def test_generate_batch_forwards_aspect_ratio_to_image_config(self):
        with patch("src.infra.gateways.image.gemini_provider.get_secret", return_value="key"), \
             patch.dict(os.environ, {"GEMINI_IMAGE_ASPECT_RATIO": "4:5"}, clear=False):
            provider = GeminiProvider()

        mock_response = MagicMock()
        mock_response.candidates = [MagicMock(content=MagicMock(parts=[_make_part()]))]
        provider._client.models.generate_content = MagicMock(return_value=mock_response)

        provider.generate_batch("a prompt", 1)

        _, kwargs = provider._client.models.generate_content.call_args
        assert kwargs["config"].image_config.aspect_ratio == "4:5"


class TestGeminiProviderReferences:
    def test_generate_batch_without_references_sends_plain_prompt(self):
        with patch("src.infra.gateways.image.gemini_provider.get_secret", return_value="key"):
            provider = GeminiProvider()

        mock_response = MagicMock()
        mock_response.candidates = [MagicMock(content=MagicMock(parts=[_make_part(data=b"x")]))]
        provider._client.models.generate_content = MagicMock(return_value=mock_response)

        results = provider.generate_batch("a prompt", 1)

        assert results[0].data == b"x"
        _, kwargs = provider._client.models.generate_content.call_args
        assert kwargs["contents"] == "a prompt"

    def test_generate_batch_with_references_prepends_reference_parts(self):
        from src.infra.gateways.image.base import ReferenceImage

        with patch("src.infra.gateways.image.gemini_provider.get_secret", return_value="key"):
            provider = GeminiProvider()

        mock_response = MagicMock()
        mock_response.candidates = [MagicMock(content=MagicMock(parts=[_make_part()]))]
        provider._client.models.generate_content = MagicMock(return_value=mock_response)

        references = [ReferenceImage(data=b"ref", mime="image/png", label="brand anchor")]
        provider.generate_batch("a prompt", 1, references=references)

        _, kwargs = provider._client.models.generate_content.call_args
        # 2 reference parts (label + bytes) + o prompt final
        assert len(kwargs["contents"]) == 3
        assert kwargs["contents"][-1] == "a prompt"

    @pytest.mark.parametrize("n", [1, 2, 3])
    def test_generate_batch_calls_api_once_per_n(self, n):
        with patch("src.infra.gateways.image.gemini_provider.get_secret", return_value="key"):
            provider = GeminiProvider()

        mock_response = MagicMock()
        mock_response.candidates = [MagicMock(content=MagicMock(parts=[_make_part()]))]
        provider._client.models.generate_content = MagicMock(return_value=mock_response)

        results = provider.generate_batch("a prompt", n)

        assert provider._client.models.generate_content.call_count == n
        assert len(results) == n
