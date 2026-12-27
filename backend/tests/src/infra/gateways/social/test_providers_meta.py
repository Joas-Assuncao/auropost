from urllib.parse import parse_qs, urlparse

from src.infra.gateways.social.providers.meta import facebook_provider


class TestMetaProvider:
    def test_facebook_build_auth_url_contains_required_params(self):
        # Arrange
        provider = facebook_provider()

        # Act
        url = provider.build_auth_url("STATE-VAL")

        # Assert
        parsed = urlparse(url)
        qs = parse_qs(parsed.query)
        assert parsed.netloc == "www.facebook.com"
        assert qs["client_id"] == ["test-meta-id"]
        assert qs["state"] == ["STATE-VAL"]
        assert "pages_manage_posts" in qs["scope"][0]
        assert "redirect_uri" in qs

    def test_facebook_does_not_include_instagram_scopes(self):
        # Arrange
        provider = facebook_provider()

        # Act
        url = provider.build_auth_url("S")

        # Assert
        scope = parse_qs(urlparse(url).query)["scope"][0]
        assert "instagram_business_basic" not in scope
        assert "instagram_business_content_publish" not in scope
