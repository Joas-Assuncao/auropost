from __future__ import annotations

import urllib.parse
from unittest.mock import MagicMock, patch

import pytest

from src.infra.gateways.social import config as social_config
from src.infra.gateways.social.providers import instagram as instagram_module


class TestCallbackUrl:
    @pytest.mark.parametrize("platform", ["instagram", "linkedin", "facebook"])
    def test_builds_path_per_platform(self, platform):
        url = social_config.callback_url(platform, "https://api.auropost.com")

        assert url == f"https://api.auropost.com/integrations/oauth/{platform}/callback"

    def test_strips_trailing_slash_from_base_url(self):
        url = social_config.callback_url("instagram", "https://api.auropost.com/")

        assert url == "https://api.auropost.com/integrations/oauth/instagram/callback"

    def test_falls_back_to_api_base_url_env_value(self):
        with patch.object(social_config, "API_BASE_URL", "https://api.auropost.com/"):
            url = social_config.callback_url("instagram")

        assert url == "https://api.auropost.com/integrations/oauth/instagram/callback"


class TestResolveApiBaseUrl:
    def test_uses_configured_base_url_without_trailing_slash(self):
        with patch.object(social_config, "API_BASE_URL", "https://api.auropost.com/"):
            base = social_config.resolve_api_base_url()

        assert base == "https://api.auropost.com"

    def test_prefers_request_base_url_when_given(self):
        request = MagicMock()
        request.base_url = "https://from-request.test/"

        base = social_config.resolve_api_base_url(request)

        assert base == "https://from-request.test"


class TestInstagramAuthUrl:
    def test_redirect_uri_matches_registered_callback(self):
        with patch.object(social_config, "get_instagram_client_id", return_value="123"):
            url = instagram_module._InstagramProvider().build_auth_url(
                "STATE", base_url="https://api.auropost.com"
            )

        query = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
        assert query["redirect_uri"] == [
            "https://api.auropost.com/integrations/oauth/instagram/callback"
        ]
        assert query["client_id"] == ["123"]
        assert query["state"] == ["STATE"]
