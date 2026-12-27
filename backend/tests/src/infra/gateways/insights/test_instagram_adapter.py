from __future__ import annotations

import httpx
import pytest

from src.infra.gateways.insights.instagram_adapter import (
    InstagramInsightsAdapter,
    InstagramRateLimitError,
)


def _mock_client(monkeypatch, handler) -> None:
    transport = httpx.MockTransport(handler)
    original_init = httpx.AsyncClient.__init__

    def patched_init(self, *args, **kwargs):
        kwargs["transport"] = transport
        original_init(self, *args, **kwargs)

    monkeypatch.setattr(httpx.AsyncClient, "__init__", patched_init)


@pytest.mark.asyncio
async def test_fetch_post_metrics_happy_path(monkeypatch):
    def handler(request: httpx.Request) -> httpx.Response:
        metric = request.url.params.get("metric")
        if metric == "views":
            return httpx.Response(200, json={"data": [{"name": "views", "values": [{"value": 500}]}]})
        return httpx.Response(
            200,
            json={
                "data": [
                    {"name": "reach", "values": [{"value": 1000}]},
                    {"name": "likes", "values": [{"value": 50}]},
                    {"name": "comments", "values": [{"value": 5}]},
                    {"name": "saved", "values": [{"value": 10}]},
                    {"name": "shares", "values": [{"value": 2}]},
                    {"name": "total_interactions", "values": [{"value": 67}]},
                ]
            },
        )

    _mock_client(monkeypatch, handler)
    reading = await InstagramInsightsAdapter().fetch_post_metrics("123", "token")

    assert reading.status == "ok"
    assert reading.reach == 1000
    assert reading.views == 500
    assert reading.total_interactions == 67


@pytest.mark.asyncio
async def test_fetch_post_metrics_falls_back_to_impressions_when_views_unavailable(monkeypatch):
    def handler(request: httpx.Request) -> httpx.Response:
        metric = request.url.params.get("metric")
        if metric == "views":
            return httpx.Response(400, json={"error": {"code": 100, "message": "invalid metric"}})
        if metric == "impressions":
            return httpx.Response(200, json={"data": [{"name": "impressions", "values": [{"value": 300}]}]})
        return httpx.Response(200, json={"data": [{"name": "reach", "values": [{"value": 800}]}]})

    _mock_client(monkeypatch, handler)
    reading = await InstagramInsightsAdapter().fetch_post_metrics("123", "token")

    assert reading.status == "ok"
    assert reading.views == 300


@pytest.mark.asyncio
async def test_fetch_post_metrics_marks_partial_when_no_view_metric_available(monkeypatch):
    def handler(request: httpx.Request) -> httpx.Response:
        metric = request.url.params.get("metric")
        if metric in ("views", "impressions"):
            return httpx.Response(400, json={"error": {"code": 100, "message": "invalid metric"}})
        return httpx.Response(200, json={"data": [{"name": "reach", "values": [{"value": 800}]}]})

    _mock_client(monkeypatch, handler)
    reading = await InstagramInsightsAdapter().fetch_post_metrics("123", "token")

    assert reading.status == "partial"
    assert reading.views is None
    assert reading.reach == 800


@pytest.mark.asyncio
async def test_fetch_post_metrics_media_not_found(monkeypatch):
    def handler(request: httpx.Request) -> httpx.Response:  # noqa: ARG001
        return httpx.Response(400, json={"error": {"code": 10, "message": "unsupported request"}})

    _mock_client(monkeypatch, handler)
    reading = await InstagramInsightsAdapter().fetch_post_metrics("123", "token")

    assert reading.status == "error"
    assert reading.error_code == "media_not_found"


@pytest.mark.asyncio
async def test_fetch_post_metrics_raises_on_rate_limit(monkeypatch):
    def handler(request: httpx.Request) -> httpx.Response:  # noqa: ARG001
        return httpx.Response(429, json={"error": {"message": "rate limited"}})

    _mock_client(monkeypatch, handler)

    with pytest.raises(InstagramRateLimitError):
        await InstagramInsightsAdapter().fetch_post_metrics("123", "token")


@pytest.mark.asyncio
async def test_list_recent_media_happy_path(monkeypatch):
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.params.get("fields") == "id,caption,media_type,media_product_type,permalink,timestamp"
        assert request.url.params.get("limit") == "30"
        return httpx.Response(
            200,
            json={"data": [{"id": "1", "media_product_type": "FEED"}, {"id": "2", "media_product_type": "REELS"}]},
        )

    _mock_client(monkeypatch, handler)
    media = await InstagramInsightsAdapter().list_recent_media("ig-user-1", "token")

    assert [item["id"] for item in media] == ["1", "2"]


@pytest.mark.asyncio
async def test_list_recent_media_raises_on_429(monkeypatch):
    def handler(request: httpx.Request) -> httpx.Response:  # noqa: ARG001
        return httpx.Response(429, json={"error": {"message": "rate limited"}})

    _mock_client(monkeypatch, handler)

    with pytest.raises(InstagramRateLimitError):
        await InstagramInsightsAdapter().list_recent_media("ig-user-1", "token")


@pytest.mark.asyncio
async def test_list_recent_media_raises_on_rate_limit_error_code(monkeypatch):
    def handler(request: httpx.Request) -> httpx.Response:  # noqa: ARG001
        return httpx.Response(400, json={"error": {"code": 4, "message": "app rate limit"}})

    _mock_client(monkeypatch, handler)

    with pytest.raises(InstagramRateLimitError):
        await InstagramInsightsAdapter().list_recent_media("ig-user-1", "token")


@pytest.mark.asyncio
async def test_list_recent_media_returns_empty_on_other_errors(monkeypatch):
    def handler(request: httpx.Request) -> httpx.Response:  # noqa: ARG001
        return httpx.Response(400, json={"error": {"code": 100, "message": "invalid request"}})

    _mock_client(monkeypatch, handler)
    media = await InstagramInsightsAdapter().list_recent_media("ig-user-1", "token")

    assert media == []
