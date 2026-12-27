from __future__ import annotations

import io
import json
from unittest.mock import patch

import pytest
from jose import JWTError

from src.application.errors.http.unauthorized import Unauthorized
from src.main.utils import jwt_validator
from src.main.utils.jwt_validator import validate_id_token


@pytest.fixture(autouse=True)
def reset_jwks_cache():
    jwt_validator._jwks_cache = None
    yield
    jwt_validator._jwks_cache = None


def _jwks_response(keys: list[dict]) -> io.BytesIO:
    return io.BytesIO(json.dumps({"keys": keys}).encode("utf-8"))


class TestValidateIdToken:
    def test_raises_unauthorized_when_token_empty(self):
        with pytest.raises(Unauthorized):
            validate_id_token("", "aud", "iss", "https://x/jwks.json")

    def test_raises_unauthorized_when_kid_not_found(self):
        with patch("urllib.request.urlopen", return_value=_jwks_response([{"kid": "other"}])), patch("jose.jwt.get_unverified_header", return_value={"kid": "abc"}), pytest.raises(Unauthorized):
            validate_id_token("tok", "aud", "iss", "https://x/jwks.json")

    def test_raises_unauthorized_on_invalid_signature(self):
        with patch("urllib.request.urlopen", return_value=_jwks_response([{"kid": "abc"}])), patch("jose.jwt.get_unverified_header", return_value={"kid": "abc"}), patch("jose.jwt.decode", side_effect=JWTError("bad sig")), pytest.raises(Unauthorized):
            validate_id_token("tok", "aud", "iss", "https://x/jwks.json")

    def test_returns_claims_on_success(self):
        claims = {"sub": "user-1", "email": "x@y.com", "custom:db_user_id": "db-1"}
        with patch("urllib.request.urlopen", return_value=_jwks_response([{"kid": "abc"}])), patch("jose.jwt.get_unverified_header", return_value={"kid": "abc"}), patch("jose.jwt.decode", return_value=claims):
            result = validate_id_token("tok", "aud", "iss", "https://x/jwks.json")
        assert result == claims

    def test_jwks_cache_avoids_second_fetch(self):
        claims = {"sub": "s"}
        with patch("urllib.request.urlopen", return_value=_jwks_response([{"kid": "abc"}])) as mock_open:
            with patch("jose.jwt.get_unverified_header", return_value={"kid": "abc"}), patch("jose.jwt.decode", return_value=claims):
                validate_id_token("tok", "aud", "iss", "https://x/jwks.json")
            with patch("jose.jwt.get_unverified_header", return_value={"kid": "abc"}), patch("jose.jwt.decode", return_value=claims):
                validate_id_token("tok2", "aud", "iss", "https://x/jwks.json")
        assert mock_open.call_count == 1
