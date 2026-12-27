from unittest.mock import AsyncMock, MagicMock, patch
from urllib.parse import parse_qs, urlparse

import pytest

from src.application.errors.http.bad_request import BadRequest
from src.infra.gateways.social.providers.instagram import instagram_provider


def _mock_response(status_code=200, json_data=None):
    resp = MagicMock()
    resp.status_code = status_code
    resp.json.return_value = json_data or {}
    resp.text = str(json_data)
    return resp


class TestInstagramProviderBuildAuthUrl:
    def test_points_to_instagram_oauth_endpoint(self):
        url = instagram_provider().build_auth_url("STATE")
        parsed = urlparse(url)
        assert parsed.netloc == "www.instagram.com"
        assert parsed.path == "/oauth/authorize"

    def test_contains_required_params(self):
        url = instagram_provider().build_auth_url("MY-STATE")
        qs = parse_qs(urlparse(url).query)
        assert qs["client_id"] == ["test-instagram-id"]
        assert qs["state"] == ["MY-STATE"]
        assert qs["response_type"] == ["code"]
        assert "redirect_uri" in qs

    def test_includes_instagram_business_scopes(self):
        url = instagram_provider().build_auth_url("S")
        qs = parse_qs(urlparse(url).query)
        scope = qs["scope"][0]
        assert "instagram_business_basic" in scope
        assert "instagram_business_content_publish" in scope

    def test_does_not_include_facebook_pages_scopes(self):
        url = instagram_provider().build_auth_url("S")
        scope = parse_qs(urlparse(url).query)["scope"][0]
        assert "pages_show_list" not in scope
        assert "pages_manage_posts" not in scope

    def test_includes_insights_scope_in_dev(self, monkeypatch):
        monkeypatch.setenv("STAGE", "dev")
        url = instagram_provider().build_auth_url("S")
        scope = parse_qs(urlparse(url).query)["scope"][0]
        assert "instagram_business_manage_insights" in scope

    def test_excludes_insights_scope_outside_dev(self, monkeypatch):
        monkeypatch.setenv("STAGE", "prod")
        url = instagram_provider().build_auth_url("S")
        scope = parse_qs(urlparse(url).query)["scope"][0]
        assert "instagram_business_manage_insights" not in scope
        assert "instagram_business_basic" in scope
        assert "instagram_business_content_publish" in scope


class TestInstagramProviderExchangeCode:
    @pytest.mark.asyncio
    async def test_exchanges_short_and_long_lived_tokens(self):
        short_resp = _mock_response(json_data={"access_token": "short-token", "user_id": "123"})
        long_resp = _mock_response(json_data={"access_token": "long-token", "expires_in": 5183944})

        mock_client = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client.post = AsyncMock(return_value=short_resp)
        mock_client.get = AsyncMock(return_value=long_resp)

        with patch("src.infra.gateways.social.providers.instagram.httpx.AsyncClient", return_value=mock_client):
            tokens = await instagram_provider().exchange_code("auth-code")

        assert tokens.access_token == "long-token"
        assert tokens.expires_in == 5183944
        mock_client.post.assert_called_once()
        mock_client.get.assert_called_once()

    @pytest.mark.asyncio
    async def test_short_token_uses_form_urlencoded(self):
        short_resp = _mock_response(json_data={"access_token": "short", "user_id": "1"})
        long_resp = _mock_response(json_data={"access_token": "long", "expires_in": 100})

        mock_client = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client.post = AsyncMock(return_value=short_resp)
        mock_client.get = AsyncMock(return_value=long_resp)

        with patch("src.infra.gateways.social.providers.instagram.httpx.AsyncClient", return_value=mock_client):
            await instagram_provider().exchange_code("code")

        call_kwargs = mock_client.post.call_args[1]
        assert "data" in call_kwargs, "Short-token POST must use form data (data=), not query params"

    @pytest.mark.asyncio
    async def test_raises_400_on_short_token_failure(self):
        mock_client = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client.post = AsyncMock(return_value=_mock_response(status_code=400, json_data={"error": "bad code"}))

        with patch("src.infra.gateways.social.providers.instagram.httpx.AsyncClient", return_value=mock_client), pytest.raises(BadRequest) as exc:
            await instagram_provider().exchange_code("bad-code")
        assert exc.value.status_code == 400

    @pytest.mark.asyncio
    async def test_raises_400_on_long_token_failure(self):
        short_resp = _mock_response(json_data={"access_token": "short", "user_id": "1"})

        mock_client = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client.post = AsyncMock(return_value=short_resp)
        mock_client.get = AsyncMock(return_value=_mock_response(status_code=500, json_data={"error": "server error"}))

        with patch("src.infra.gateways.social.providers.instagram.httpx.AsyncClient", return_value=mock_client), pytest.raises(BadRequest) as exc:
            await instagram_provider().exchange_code("code")
        assert exc.value.status_code == 400


class TestInstagramProviderFetchAccount:
    @pytest.mark.asyncio
    async def test_returns_account_from_me_endpoint(self):
        from src.infra.gateways.social.providers.base import ProviderTokens

        me_resp = _mock_response(json_data={"id": "17841401234567890", "username": "my_brand", "account_type": "BUSINESS"})

        mock_client = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client.get = AsyncMock(return_value=me_resp)

        tokens = ProviderTokens(access_token="long-token", scopes=["instagram_business_basic"])

        with patch("src.infra.gateways.social.providers.instagram.httpx.AsyncClient", return_value=mock_client):
            account, returned_tokens = await instagram_provider().fetch_account(tokens)

        assert account.external_id == "17841401234567890"
        assert account.username == "my_brand"
        assert returned_tokens.access_token == "long-token"

    @pytest.mark.asyncio
    async def test_me_endpoint_uses_graph_instagram_com(self):
        from src.infra.gateways.social.providers.base import ProviderTokens

        me_resp = _mock_response(json_data={"id": "123", "username": "brand"})

        mock_client = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client.get = AsyncMock(return_value=me_resp)

        tokens = ProviderTokens(access_token="token", scopes=[])

        with patch("src.infra.gateways.social.providers.instagram.httpx.AsyncClient", return_value=mock_client):
            await instagram_provider().fetch_account(tokens)

        call_url = mock_client.get.call_args[0][0]
        assert "graph.instagram.com" in call_url
        assert "graph.facebook.com" not in call_url

    @pytest.mark.asyncio
    async def test_raises_400_on_me_failure(self):
        from src.infra.gateways.social.providers.base import ProviderTokens

        mock_client = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client.get = AsyncMock(return_value=_mock_response(status_code=403, json_data={"error": "forbidden"}))

        tokens = ProviderTokens(access_token="expired-token", scopes=[])

        with patch("src.infra.gateways.social.providers.instagram.httpx.AsyncClient", return_value=mock_client), pytest.raises(BadRequest) as exc:
            await instagram_provider().fetch_account(tokens)
        assert exc.value.status_code == 400
