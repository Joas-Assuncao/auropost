from __future__ import annotations

import uuid
from unittest.mock import AsyncMock, MagicMock, call, patch

import pytest

from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.errors.http.bad_request import BadRequest
from src.application.usecases.social.build_connect_url_usecase import (
    BuildConnectUrlInput,
    BuildConnectUrlUseCase,
)
from src.application.usecases.social.connect_callback_usecase import (
    ConnectCallbackInput,
    ConnectCallbackUseCase,
)
from src.application.usecases.social.disconnect_account_usecase import (
    DisconnectAccountInput,
    DisconnectAccountUseCase,
)
from src.infra.gateways.jobs.base import WorkerKey
from src.infra.gateways.social.oauth_state import OAuthStateError, StatePayload
from src.infra.gateways.social.providers.base import ProviderAccount, ProviderTokens

_URL = "src.application.usecases.social.build_connect_url_usecase"
_CB = "src.application.usecases.social.connect_callback_usecase"
_DC = "src.application.usecases.social.disconnect_account_usecase"


def _make_uow():
    uow = MagicMock()
    uow.__enter__ = MagicMock(return_value=MagicMock())
    uow.__exit__ = MagicMock(return_value=False)
    return uow


class TestBuildConnectUrlUseCase:
    def _run(self, platform: str, provider, origin=None, return_path=None):
        with patch(f"{_URL}.get_provider", return_value=provider), \
                patch(f"{_URL}.assert_workspace_access"), \
                patch(f"{_URL}.issue_state", return_value="STATE") as issue, \
                patch(f"{_URL}.resolve_api_base_url", return_value="https://api.test"):
            url = BuildConnectUrlUseCase(_make_uow()).execute(
                BuildConnectUrlInput(
                    workspace_id=str(uuid.uuid4()),
                    platform=platform,
                    account_id=str(uuid.uuid4()),
                    origin=origin,
                    return_path=return_path,
                )
            )
        return url, issue

    def test_issues_state_and_builds_provider_url(self):
        provider = MagicMock()
        provider.build_auth_url.return_value = "https://provider/auth"

        url, issue = self._run("instagram", provider, origin="https://app", return_path="/x")

        assert url == "https://provider/auth"
        assert issue.call_args.kwargs == {"code_verifier": None, "origin": "https://app", "return_path": "/x"}
        provider.build_auth_url.assert_called_once_with("STATE", code_challenge=None, base_url="https://api.test")

    def test_twitter_uses_pkce(self):
        provider = MagicMock()

        with patch(f"{_URL}.generate_pkce_pair", return_value=("verifier", "challenge")):
            _url, issue = self._run("twitter", provider)

        assert issue.call_args.kwargs["code_verifier"] == "verifier"
        assert provider.build_auth_url.call_args.kwargs["code_challenge"] == "challenge"

    def test_unsupported_platform_raises_not_found_before_db(self):
        uow = _make_uow()

        with pytest.raises(ResourceNotFound):
            BuildConnectUrlUseCase(uow).execute(
                BuildConnectUrlInput(workspace_id=str(uuid.uuid4()), platform="myspace", account_id=str(uuid.uuid4()))
            )

        uow.__enter__.assert_not_called()


def _payload(platform="instagram", **overrides) -> StatePayload:
    base = dict(workspace_id=uuid.uuid4(), platform=platform, nonce="n", code_verifier=None, origin="https://app", return_path="/back")
    base.update(overrides)
    return StatePayload(**base)


class TestConnectCallbackUseCase:
    async def _run(self, repo, payload, provider=None, dispatcher=None):
        provider = provider or MagicMock()
        provider.exchange_code = AsyncMock(return_value=ProviderTokens(access_token="raw"))
        provider.fetch_account = AsyncMock(
            return_value=(ProviderAccount(external_id="ext", username="user"), ProviderTokens(access_token="final"))
        )
        dispatcher = dispatcher or MagicMock()
        with patch(f"{_CB}.verify_state", return_value=payload), \
                patch(f"{_CB}.get_provider", return_value=provider), \
                patch(f"{_CB}.resolve_api_base_url", return_value="https://api.test"), \
                patch("src.infra.gateways.jobs.factory.get_worker_dispatcher", return_value=dispatcher):
            result = await ConnectCallbackUseCase(repo, _make_uow()).execute(
                ConnectCallbackInput(platform="instagram", code="code", state="state")
            )
        return result, provider, dispatcher

    async def test_persists_account_and_dispatches_editorial_plan_and_external_posts_sync_for_instagram(self):
        repo = MagicMock()
        social_account = MagicMock()
        social_account.id = uuid.uuid4()
        repo.upsert.return_value = social_account
        payload = _payload()

        result, provider, dispatcher = await self._run(repo, payload)

        provider.exchange_code.assert_awaited_once_with("code", code_verifier=None, base_url="https://api.test")
        ws, platform, account, tokens = repo.upsert.call_args.args
        assert (ws, platform, account.external_id, tokens.access_token) == (payload.workspace_id, "instagram", "ext", "final")
        assert dispatcher.dispatch.call_args_list == [
            call(WorkerKey.editorial_plan, {"workspace_id": str(payload.workspace_id)}),
            call(
                WorkerKey.external_posts_sync,
                {"social_account_id": str(social_account.id), "force_refresh_metrics": False},
            ),
        ]
        assert (result.workspace_id, result.origin, result.return_path) == (payload.workspace_id, "https://app", "/back")

    async def test_does_not_dispatch_external_posts_sync_for_non_instagram_platform(self):
        repo = MagicMock()
        social_account = MagicMock()
        social_account.id = uuid.uuid4()
        repo.upsert.return_value = social_account
        payload = _payload(platform="linkedin")

        with patch(f"{_CB}.verify_state", return_value=payload), \
                patch(f"{_CB}.get_provider", return_value=MagicMock(
                    exchange_code=AsyncMock(return_value=ProviderTokens(access_token="raw")),
                    fetch_account=AsyncMock(
                        return_value=(ProviderAccount(external_id="ext", username="user"), ProviderTokens(access_token="final"))
                    ),
                )), \
                patch(f"{_CB}.resolve_api_base_url", return_value="https://api.test"), \
                patch("src.infra.gateways.jobs.factory.get_worker_dispatcher", return_value=MagicMock()) as get_dispatcher:
            await ConnectCallbackUseCase(repo, _make_uow()).execute(
                ConnectCallbackInput(platform="linkedin", code="code", state="state")
            )

        dispatcher = get_dispatcher.return_value
        assert dispatcher.dispatch.call_args_list == [
            call(WorkerKey.editorial_plan, {"workspace_id": str(payload.workspace_id)}),
        ]

    async def test_rejects_invalid_state(self):
        with patch(f"{_CB}.verify_state", side_effect=OAuthStateError("invalid or expired state")), \
                pytest.raises(BadRequest, match="invalid or expired"):
            await ConnectCallbackUseCase(MagicMock(), _make_uow()).execute(
                ConnectCallbackInput(platform="instagram", code="c", state="bad")
            )

    async def test_rejects_platform_mismatch(self):
        repo = MagicMock()

        with patch(f"{_CB}.verify_state", return_value=_payload(platform="linkedin")), \
                pytest.raises(BadRequest, match="mismatch"):
            await ConnectCallbackUseCase(repo, _make_uow()).execute(
                ConnectCallbackInput(platform="instagram", code="c", state="s")
            )

        repo.upsert.assert_not_called()


class TestDisconnectAccountUseCase:
    @pytest.mark.parametrize("removed", [True, False])
    def test_returns_repository_result(self, removed):
        repo = MagicMock()
        repo.soft_delete.return_value = removed
        ws_id = uuid.uuid4()

        with patch(f"{_DC}.assert_workspace_access"):
            result = DisconnectAccountUseCase(repo, _make_uow()).execute(
                DisconnectAccountInput(workspace_id=str(ws_id), platform="linkedin", account_id=str(uuid.uuid4()))
            )

        assert result is removed
        repo.soft_delete.assert_called_once_with(ws_id, "linkedin")
