import time
import uuid

import pytest

from src.infra.gateways.social.oauth_state import (
    OAuthStateError,
    issue_state,
    verify_state,
)


class TestOAuthState:
    def test_issue_and_verify_roundtrip(self):
        # Arrange
        ws = uuid.uuid4()

        # Act
        token = issue_state(ws, "instagram", code_verifier="abc123")
        payload = verify_state(token)

        # Assert
        assert payload.workspace_id == ws
        assert payload.platform == "instagram"
        assert payload.code_verifier == "abc123"
        assert payload.nonce

    def test_verify_rejects_tampered_token(self):
        # Arrange
        ws = uuid.uuid4()
        token = issue_state(ws, "facebook")

        # Act & Assert
        with pytest.raises(OAuthStateError):
            verify_state(token + "tamper")

    def test_verify_rejects_expired_token(self):
        # Arrange — craft a JWT whose exp is already in the past
        from jose import jwt

        from src.infra.gateways.social import config as social_config

        past = int(time.time()) - 10
        expired = jwt.encode(
            {"ws": str(uuid.uuid4()), "pl": "linkedin", "n": "x", "iat": past - 600, "exp": past},
            social_config.get_oauth_state_secret(),
            algorithm="HS256",
        )

        # Act & Assert
        with pytest.raises(OAuthStateError):
            verify_state(expired)
