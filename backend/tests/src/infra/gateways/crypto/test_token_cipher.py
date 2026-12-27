import pytest

from src.infra.gateways.crypto.token_cipher import TokenCipherError, decrypt, encrypt


class TestTokenCipher:
    def test_encrypt_then_decrypt_roundtrip(self):
        # Arrange
        plaintext = "EAAGm0PX4ZCpsBOZC...super_secret_token"

        # Act
        cipher = encrypt(plaintext)
        result = decrypt(cipher)

        # Assert
        assert cipher != plaintext
        assert result == plaintext

    def test_encrypt_empty_returns_empty(self):
        # Act & Assert
        assert encrypt("") == ""
        assert decrypt("") == ""

    def test_decrypt_invalid_token_raises(self):
        # Act & Assert
        with pytest.raises(TokenCipherError):
            decrypt("not-a-valid-fernet-token")

    def test_missing_key_raises(self, monkeypatch):
        # Arrange
        from src.infra.gateways.crypto import token_cipher

        token_cipher._get_cipher.cache_clear()
        monkeypatch.setenv("TOKEN_ENCRYPTION_KEY", "")

        # Act & Assert
        with pytest.raises(TokenCipherError):
            encrypt("anything")

        # Cleanup: restore the cache for downstream tests in the same session
        token_cipher._get_cipher.cache_clear()
