from urllib.parse import parse_qs, urlparse

from src.infra.gateways.social.providers.linkedin import linkedin_provider


class TestLinkedInProvider:
    def test_build_auth_url_includes_w_member_social_scope(self):
        # Arrange
        provider = linkedin_provider()

        # Act
        url = provider.build_auth_url("STATE")

        # Assert
        parsed = urlparse(url)
        qs = parse_qs(parsed.query)
        assert parsed.netloc == "www.linkedin.com"
        assert qs["client_id"] == ["test-linkedin-id"]
        assert qs["state"] == ["STATE"]
        assert "w_member_social" in qs["scope"][0]
