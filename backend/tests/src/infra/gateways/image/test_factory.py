import os
from unittest.mock import MagicMock, patch

import pytest

from src.infra.gateways.image.base import GeneratedImage
from src.infra.gateways.image.fallback_provider import FallbackImageProvider


class TestGetImageProvider:
    def test_returns_fallback_provider(self):
        with patch.dict(os.environ, {"IMAGE_PROVIDER": "gpt"}, clear=False):
            from src.infra.gateways.image.factory import get_image_provider

            result = get_image_provider()

            assert isinstance(result, FallbackImageProvider)

    def test_raises_for_unknown_provider(self):
        with patch.dict(os.environ, {"IMAGE_PROVIDER": "unknown_provider"}, clear=False):
            from src.infra.gateways.image.factory import get_image_provider

            with pytest.raises(ValueError, match="Unknown IMAGE_PROVIDER"):
                get_image_provider()

    def test_principal_comes_first(self):
        with patch.dict(os.environ, {"IMAGE_PROVIDER": "gpt"}, clear=False):
            from src.infra.gateways.image.factory import get_image_provider

            result = get_image_provider()
            names = [name for name, _ in result._factories]

        assert names[0] == "gpt"
        assert set(names) == {"gpt", "higgsfield", "gemini", "grok"}

    def test_default_uses_gemini_first(self):
        env = {k: v for k, v in os.environ.items() if k != "IMAGE_PROVIDER"}
        with patch.dict(os.environ, env, clear=True):
            from src.infra.gateways.image.factory import get_image_provider

            result = get_image_provider()
            names = [name for name, _ in result._factories]

        assert names[0] == "gemini"
        assert names == ["gemini", "gpt", "grok", "higgsfield"]

    def test_providers_are_loaded_lazily(self):
        with patch.dict(os.environ, {"IMAGE_PROVIDER": "gpt"}, clear=False), patch("src.infra.gateways.image.factory._load_provider") as mock_load:
            from src.infra.gateways.image.factory import get_image_provider

            get_image_provider()

            mock_load.assert_not_called()

    def test_gpt_only_fallback(self):
        def fake_load(name):
            if name == "gpt":
                m = MagicMock()
                m.generate_batch.return_value = [GeneratedImage(data=b"x", model="gpt-image-1")]
                return m
            raise RuntimeError(f"{name} has no credentials")

        with patch.dict(os.environ, {"IMAGE_PROVIDER": "higgsfield"}, clear=False), patch("src.infra.gateways.image.factory._load_provider", side_effect=fake_load):
            from src.infra.gateways.image.factory import get_image_provider

            provider = get_image_provider()
            result = provider.generate_batch("test", n=1)

        assert len(result) == 1
        assert result[0].model == "gpt-image-1"


class TestGetImageProviderWithOverride:
    def test_override_returns_single_provider_no_fallback(self):
        from src.infra.gateways.image.factory import get_image_provider

        result = get_image_provider("gemini:gemini-2.5-flash-image")

        assert isinstance(result, FallbackImageProvider)
        assert len(result._factories) == 1
        assert result._factories[0][0] == "gemini"

    def test_override_passes_model_to_provider(self):
        with patch("src.infra.gateways.image.factory._load_provider") as mock_load:
            from src.infra.gateways.image.factory import get_image_provider

            provider = get_image_provider("gpt:gpt-image-2")
            provider._factories[0][1]()

        mock_load.assert_called_once_with("gpt", "gpt-image-2")

    def test_override_unknown_option_raises(self):
        from src.infra.gateways.image.factory import get_image_provider

        with pytest.raises(ValueError, match="Unknown image model option"):
            get_image_provider("unknown:model")

    def test_override_strict_raises_when_single_provider_fails(self):
        def fake_load(name, model=None):
            raise RuntimeError("no credentials")

        with patch("src.infra.gateways.image.factory._load_provider", side_effect=fake_load):
            from src.infra.gateways.image.factory import get_image_provider
            from src.infra.gateways.image.fallback_provider import (
                AllImageProvidersFailedError,
            )

            provider = get_image_provider("gpt:gpt-image-1")
            with pytest.raises(AllImageProvidersFailedError):
                provider.generate_batch("test", n=1)
