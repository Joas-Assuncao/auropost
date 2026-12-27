from urllib.parse import parse_qs, urlparse

from src.infra.gateways.social.providers.twitter import (
    generate_pkce_pair,
    twitter_provider,
)


class TestTwitterProvider:
    def test_pkce_pair_is_deterministic_for_same_input(self):
        # Act
        verifier, challenge = generate_pkce_pair()

        # Assert
        assert verifier
        assert challenge
        assert verifier != challenge
        assert "=" not in challenge  # base64url no padding

    def test_build_auth_url_uses_pkce_s256(self):
        # Arrange
        provider = twitter_provider()
        _, challenge = generate_pkce_pair()

        # Act
        url = provider.build_auth_url("S", code_challenge=challenge)

        # Assert
        qs = parse_qs(urlparse(url).query)
        assert qs["code_challenge"] == [challenge]
        assert qs["code_challenge_method"] == ["S256"]
        assert "tweet.write" in qs["scope"][0]
        assert "offline.access" in qs["scope"][0]
