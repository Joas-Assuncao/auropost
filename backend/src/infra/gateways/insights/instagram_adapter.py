"""Reads per-post metrics from the Instagram Graph API.

The API rejects the whole request with error code 100 if any requested
metric is invalid for that media's type (single image vs. carousel), so
`views` is requested in a separate call with a fallback to the deprecated
`impressions` metric — a single bad metric never sinks the rest.
"""
from __future__ import annotations

import logging

import httpx

from src.infra.gateways.insights.base import InsightsProviderPort, MetricReading
from src.infra.gateways.social.config import INSTAGRAM_GRAPH_BASE as _GRAPH_BASE

logger = logging.getLogger(__name__)

_CORE_METRICS = "reach,likes,comments,saved,shares,total_interactions"
_RATE_LIMIT_ERROR_CODES = {4, 17, 32}
_MEDIA_FIELDS = "id,caption,media_type,media_product_type,permalink,timestamp"


class InstagramRateLimitError(RuntimeError):
    pass


class InstagramInsightsAdapter(InsightsProviderPort):
    platform = "instagram"
    required_scopes = ["instagram_business_manage_insights"]

    async def fetch_post_metrics(self, external_post_id: str, access_token: str) -> MetricReading:
        async with httpx.AsyncClient(timeout=15.0) as client:
            core = await self._fetch_metrics(client, external_post_id, access_token, _CORE_METRICS)
            if core is None:
                return MetricReading(status="error", error_code="media_not_found")

            status = "ok"
            views = None
            views_resp = await self._fetch_metrics(client, external_post_id, access_token, "views")
            if views_resp is not None:
                views = _extract(views_resp, "views")
            else:
                impressions_resp = await self._fetch_metrics(
                    client, external_post_id, access_token, "impressions"
                )
                if impressions_resp is not None:
                    views = _extract(impressions_resp, "impressions")
                else:
                    status = "partial"

            reach = _extract(core, "reach")
            likes = _extract(core, "likes")
            comments = _extract(core, "comments")
            saves = _extract(core, "saved")
            shares = _extract(core, "shares")
            total_interactions = _extract(core, "total_interactions")

            return MetricReading(
                reach=reach,
                views=views,
                likes=likes,
                comments=comments,
                saves=saves,
                shares=shares,
                total_interactions=total_interactions,
                raw=core,
                status=status,
            )

    async def list_recent_media(self, ig_user_id: str, access_token: str, limit: int = 30) -> list[dict]:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(
                f"{_GRAPH_BASE}/{ig_user_id}/media",
                params={"fields": _MEDIA_FIELDS, "limit": limit, "access_token": access_token},
            )
            if resp.status_code == 429:
                raise InstagramRateLimitError(f"rate limited listing media for ig_user_id={ig_user_id}")
            if resp.status_code != 200:
                body = resp.json() if resp.headers.get("content-type", "").startswith("application/json") else {}
                error_code = (body.get("error") or {}).get("code")
                if error_code in _RATE_LIMIT_ERROR_CODES:
                    raise InstagramRateLimitError(
                        f"rate limited (code={error_code}) listing media for ig_user_id={ig_user_id}"
                    )
                logger.warning(
                    "instagram media list failed ig_user_id=%s status=%s body=%s",
                    ig_user_id, resp.status_code, body,
                )
                return []
            return resp.json().get("data", [])

    async def _fetch_metrics(
        self, client: httpx.AsyncClient, media_id: str, access_token: str, metric: str
    ) -> dict | None:
        resp = await client.get(
            f"{_GRAPH_BASE}/{media_id}/insights",
            params={"metric": metric, "access_token": access_token},
        )
        if resp.status_code == 429:
            raise InstagramRateLimitError(f"rate limited fetching metric={metric} for media={media_id}")
        if resp.status_code != 200:
            body = resp.json() if resp.headers.get("content-type", "").startswith("application/json") else {}
            error_code = (body.get("error") or {}).get("code")
            if error_code in _RATE_LIMIT_ERROR_CODES:
                raise InstagramRateLimitError(
                    f"rate limited (code={error_code}) fetching metric={metric} for media={media_id}"
                )
            logger.warning(
                "instagram insights fetch failed metric=%s media=%s status=%s body=%s",
                metric, media_id, resp.status_code, body,
            )
            return None
        return resp.json()


def _extract(payload: dict, metric_name: str) -> int | None:
    for entry in payload.get("data", []):
        if entry.get("name") == metric_name:
            values = entry.get("values", [])
            if values:
                return values[0].get("value")
    return None
