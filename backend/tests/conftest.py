import pytest
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.asymmetric import rsa


@pytest.fixture(autouse=True)
def set_env_vars(monkeypatch):
    monkeypatch.setenv("AWS_REGION", "sa-east-1")
    monkeypatch.setenv("DYNAMODB_TABLE_NAME", "auropost-table")
    monkeypatch.setenv("COGNITO_USER_POOL_ID", "sa-east-1_TestPool")
    monkeypatch.setenv("COGNITO_CLIENT_ID", "test-client-id")
    monkeypatch.setenv("COGNITO_CLIENT_SECRET", "")
    monkeypatch.setenv("COGNITO_DOMAIN", "test.auth.sa-east-1.amazoncognito.com")
    monkeypatch.setenv("ALLOWED_ORIGINS", "http://localhost:5173")
    monkeypatch.setenv("FRONTEND_URL", "http://localhost:5173")
    monkeypatch.setenv("COOKIE_SECURE", "false")
    monkeypatch.setenv("API_BASE_URL", "http://localhost:8000")
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://test:test@localhost/test")
    monkeypatch.setenv("LLM_TEXT_PROVIDER", "openai")
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("OPENAI_MODEL", "gpt-4o-mini")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    monkeypatch.setenv("ANTHROPIC_MODEL", "claude-sonnet-4-20250514")
    monkeypatch.setenv("CONTENT_GENERATE_WORKER_ARN", "arn:aws:lambda:sa-east-1:000000000000:function:test-worker")
    # Social OAuth — Fernet key generated for tests only
    monkeypatch.setenv("TOKEN_ENCRYPTION_KEY", "8x6JQzYuQbPm0a9_sFq6kQk5mRkTb1fDqJCgkVhAQk0=")
    monkeypatch.setenv("OAUTH_STATE_SECRET", "test-oauth-state-secret")
    monkeypatch.setenv("META_CLIENT_ID", "test-meta-id")
    monkeypatch.setenv("META_CLIENT_SECRET", "test-meta-secret")
    monkeypatch.setenv("INSTAGRAM_CLIENT_ID", "test-instagram-id")
    monkeypatch.setenv("INSTAGRAM_CLIENT_SECRET", "test-instagram-secret")
    monkeypatch.setenv("LINKEDIN_CLIENT_ID", "test-linkedin-id")
    monkeypatch.setenv("LINKEDIN_CLIENT_SECRET", "test-linkedin-secret")
    monkeypatch.setenv("TWITTER_CLIENT_ID", "test-twitter-id")
    monkeypatch.setenv("TWITTER_CLIENT_SECRET", "test-twitter-secret")
    # Reset cached cipher and SSM cache between tests
    from src.infra.gateways.crypto import token_cipher
    from src.infra.gateways.secrets import ssm
    token_cipher._get_cipher.cache_clear()
    ssm.clear_cache()

    # Patch config module constants (already loaded at import time)
    import src.shared.config.env as config_module
    monkeypatch.setattr(config_module, "COGNITO_CLIENT_ID", "test-client-id")
    monkeypatch.setattr(config_module, "COGNITO_ISSUER", "https://cognito-idp.sa-east-1.amazonaws.com/sa-east-1_TestPool")
    monkeypatch.setattr(config_module, "JWKS_URL", "https://cognito-idp.sa-east-1.amazonaws.com/sa-east-1_TestPool/.well-known/jwks.json")
    monkeypatch.setattr(config_module, "COGNITO_DOMAIN", "test.auth.sa-east-1.amazoncognito.com")
    monkeypatch.setattr(config_module, "FRONTEND_URL", "http://localhost:5173")
    monkeypatch.setattr(config_module, "ALLOWED_ORIGINS", "http://localhost:5173")


@pytest.fixture
def rsa_key_pair():
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
        backend=default_backend(),
    )
    public_key = private_key.public_key()
    return private_key, public_key
