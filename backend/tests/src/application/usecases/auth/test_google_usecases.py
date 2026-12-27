from __future__ import annotations

import urllib.parse
from unittest.mock import MagicMock, patch

from src.application.usecases.auth.google_auth_url_usecase import (
    GoogleAuthUrlInput,
    GoogleAuthUrlUseCase,
)
from src.application.usecases.auth.google_callback_usecase import (
    GoogleCallbackInput,
    GoogleCallbackUseCase,
)
from src.application.usecases.auth.refresh_session_usecase import (
    RefreshSessionInput,
    RefreshSessionUseCase,
)
from src.infra.gateways.auth_gateway import OAuthTokens, RefreshResult

_URL_MOD = "src.application.usecases.auth.google_auth_url_usecase"
_CB_MOD = "src.application.usecases.auth.google_callback_usecase"


def _config(client_id="cid", domain="auth.test", secret=""):
    config = MagicMock()
    config.auth.cognito.client.id = client_id
    config.auth.cognito.client.secret = secret
    config.auth.cognito.domain = domain
    return config


def _make_uow():
    uow = MagicMock()
    uow.__enter__ = MagicMock(return_value=MagicMock())
    uow.__exit__ = MagicMock(return_value=False)
    return uow


class TestGoogleAuthUrlUseCase:
    def test_builds_hosted_ui_url_with_google_provider(self):
        with patch(f"{_URL_MOD}.API_BASE_URL", "https://api.test"):
            url = GoogleAuthUrlUseCase(_config()).execute(GoogleAuthUrlInput())

        parsed = urllib.parse.urlparse(url)
        query = dict(urllib.parse.parse_qsl(parsed.query))
        assert (parsed.scheme, parsed.netloc, parsed.path) == ("https", "auth.test", "/oauth2/authorize")
        assert query["identity_provider"] == "Google"
        assert query["client_id"] == "cid"
        assert query["redirect_uri"] == "https://api.test/auth/google/callback"
        assert query["response_type"] == "code"
        assert "state" not in query

    def test_signs_origin_into_state(self):
        with patch(f"{_URL_MOD}.sign_origin", return_value="signed") as sign:
            url = GoogleAuthUrlUseCase(_config()).execute(GoogleAuthUrlInput(origin="https://app.test"))

        sign.assert_called_once_with("https://app.test")
        assert dict(urllib.parse.parse_qsl(urllib.parse.urlparse(url).query))["state"] == "signed"


def _claims(email="a@b.com", sub="sub-1", **extra):
    return {"email": email, "sub": sub, "name": "Ana", **extra}


def _gateway(claims):
    gateway = MagicMock()
    gateway.exchange_code_for_tokens.return_value = OAuthTokens(id_token="idt", refresh_token="rt")
    gateway.unverified_claims.return_value = claims
    return gateway


def _run(gateway, users, orgs, state=None):
    with patch(f"{_CB_MOD}.verify_origin", return_value="https://app.test") as verify, \
            patch(f"{_CB_MOD}.bootstrap_organization_for_user") as bootstrap:
        result = GoogleCallbackUseCase(gateway, users, orgs, _make_uow()).execute(
            GoogleCallbackInput(code="code", state=state)
        )
    return result, verify, bootstrap


class TestGoogleCallbackUseCase:
    def test_creates_user_and_org_for_new_email_and_syncs_claim(self):
        gateway = _gateway(_claims(identities=[{"userId": "g-1"}]))
        users = MagicMock()
        users.find_by_cognito_sub.return_value = None
        users.find_by_email.return_value = None
        orgs = MagicMock()

        result, _verify, bootstrap = _run(gateway, users, orgs, state="tok")

        saved = users.save.call_args.args[0]
        assert (saved.email, saved.cognito_sub, saved.google_id, saved.name) == ("a@b.com", "sub-1", "g-1", "Ana")
        bootstrap.assert_called_once_with(orgs, saved)
        gateway.update_db_user_id.assert_called_once_with("sub-1", saved.id)
        assert (result.id_token, result.refresh_token, result.origin) == ("idt", "rt", "https://app.test")

    def test_links_existing_email_account_to_federated_sub(self):
        gateway = _gateway(_claims(identities=[{"userId": "g-1"}]))
        existing = MagicMock(google_id=None)
        existing.id = "u-1"
        users = MagicMock()
        users.find_by_cognito_sub.return_value = None
        users.find_by_email.return_value = existing
        orgs = MagicMock()
        orgs.find_membership_by_user_id.return_value = MagicMock()

        _run(gateway, users, orgs)

        assert existing.cognito_sub == "sub-1"
        assert existing.google_id == "g-1"
        users.save.assert_called_once_with(existing)
        gateway.update_db_user_id.assert_called_once_with("sub-1", "u-1")

    def test_existing_user_with_membership_is_noop(self):
        gateway = _gateway(_claims())
        existing = MagicMock()
        users = MagicMock()
        users.find_by_cognito_sub.return_value = existing
        orgs = MagicMock()
        orgs.find_membership_by_user_id.return_value = MagicMock()

        _result, _verify, bootstrap = _run(gateway, users, orgs)

        users.save.assert_not_called()
        bootstrap.assert_not_called()
        gateway.update_db_user_id.assert_not_called()

    def test_existing_user_without_membership_gets_default_org(self):
        gateway = _gateway(_claims())
        existing = MagicMock()
        users = MagicMock()
        users.find_by_cognito_sub.return_value = existing
        orgs = MagicMock()
        orgs.find_membership_by_user_id.return_value = None

        _result, _verify, bootstrap = _run(gateway, users, orgs)

        bootstrap.assert_called_once_with(orgs, existing)
        gateway.update_db_user_id.assert_not_called()

    def test_undecodable_token_skips_upsert_but_still_returns_tokens(self):
        gateway = _gateway(None)
        users = MagicMock()

        result, _verify, _bootstrap = _run(gateway, users, MagicMock())

        users.find_by_cognito_sub.assert_not_called()
        assert result.id_token == "idt"

    def test_db_failure_never_blocks_login(self):
        gateway = _gateway(_claims())
        users = MagicMock()
        users.find_by_cognito_sub.side_effect = RuntimeError("db down")

        result, _verify, _bootstrap = _run(gateway, users, MagicMock())

        assert result.id_token == "idt"
        gateway.update_db_user_id.assert_not_called()

    def test_token_exchange_uses_same_redirect_uri_as_authorize_url(self):
        gateway = _gateway(None)

        with patch(f"{_CB_MOD}.API_BASE_URL", "https://api.test"), patch(f"{_URL_MOD}.API_BASE_URL", "https://api.test"):
            authorize_url = GoogleAuthUrlUseCase(_config()).execute(GoogleAuthUrlInput())
            _run(gateway, MagicMock(), MagicMock())

        authorize_redirect = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(authorize_url).query))["redirect_uri"]
        gateway.exchange_code_for_tokens.assert_called_once_with("code", authorize_redirect)

    def test_no_state_means_no_origin(self):
        gateway = _gateway(None)

        result, verify, _bootstrap = _run(gateway, MagicMock(), MagicMock(), state=None)

        verify.assert_not_called()
        assert result.origin is None


class TestRefreshSessionUseCase:
    def test_delegates_to_gateway(self):
        gateway = MagicMock()
        gateway.refresh.return_value = RefreshResult(id_token="new", expires_in=3600, refresh_token="rt")

        result = RefreshSessionUseCase(gateway).execute(RefreshSessionInput(refresh_token="rt", expired_id_token="old"))

        gateway.refresh.assert_called_once_with("rt", "old")
        assert result.id_token == "new"
