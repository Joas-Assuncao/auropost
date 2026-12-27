"""Worker assíncrono — importa posts publicados no Instagram fora do Auropost
e suas métricas, para uma única conta social.

Disparado pelo `social_connect_callback` (sync inicial, `force_refresh_metrics=False`)
e pelo `external_posts_sync_orchestrator` (refresh mensal, `force_refresh_metrics=True`).

Payload: {
    "social_account_id": "<uuid>",
    "force_refresh_metrics": bool,
}
"""
from __future__ import annotations

import asyncio
import logging
import time
import uuid
from datetime import UTC, datetime
from typing import Any

from src.application.contracts.worker_handler import WorkerHandler
from src.infra.database.models.legacy.external_post import (
    ExternalPost,
    ExternalPostCollectionStatus,
    ExternalPostMetricSnapshot,
)
from src.infra.database.models.legacy.social import SocialAccount
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.infra.gateways.crypto.token_cipher import decrypt
from src.infra.gateways.insights.base import MetricReading
from src.infra.gateways.insights.factory import get_insights_provider
from src.infra.gateways.insights.instagram_adapter import InstagramRateLimitError
from src.infra.gateways.social.config import instagram_insights_scope_enabled
from src.kernel.di.injectable import injectable

logger = logging.getLogger(__name__)

_INTER_CALL_DELAY_SECONDS = 0.3
_MEDIA_LIMIT = 30
_ELIGIBLE_MEDIA_PRODUCT_TYPES = {"FEED", "REELS"}


def _resolve_active_account(session, social_account_id: uuid.UUID) -> SocialAccount | None:
    account = session.query(SocialAccount).filter(SocialAccount.id == social_account_id).first()
    if account is None:
        return None
    if account.deleted_at is None:
        return account
    return (
        session.query(SocialAccount)
        .filter(
            SocialAccount.workspace_id == account.workspace_id,
            SocialAccount.platform == account.platform,
            SocialAccount.deleted_at.is_(None),
        )
        .first()
    )


def _parse_posted_at(raw_timestamp: str | None) -> datetime | None:
    if not raw_timestamp:
        return None
    try:
        return datetime.fromisoformat(raw_timestamp)
    except ValueError:
        return None


def _upsert_external_post(session, account: SocialAccount, media_item: dict) -> ExternalPost | None:
    external_post_id = media_item.get("id")
    if not external_post_id:
        return None

    existing = (
        session.query(ExternalPost)
        .filter(
            ExternalPost.social_account_id == account.id,
            ExternalPost.external_post_id == external_post_id,
        )
        .first()
    )
    if existing is not None:
        existing.permalink = media_item.get("permalink") or existing.permalink
        existing.caption = media_item.get("caption") or existing.caption
        existing.media_type = media_item.get("media_type") or existing.media_type
        return existing

    post = ExternalPost(
        workspace_id=account.workspace_id,
        social_account_id=account.id,
        platform=account.platform,
        external_post_id=external_post_id,
        permalink=media_item.get("permalink"),
        media_type=media_item.get("media_type"),
        caption=media_item.get("caption"),
        posted_at=_parse_posted_at(media_item.get("timestamp")),
    )
    session.add(post)
    session.flush()
    return post


def _has_ok_snapshot(session, external_post_id: uuid.UUID) -> bool:
    snapshot = (
        session.query(ExternalPostMetricSnapshot)
        .filter(ExternalPostMetricSnapshot.external_post_id == external_post_id)
        .first()
    )
    return snapshot is not None and snapshot.collection_status == ExternalPostCollectionStatus.ok


def _upsert_metric_snapshot(
    session,
    post: ExternalPost,
    reading: MetricReading | None,
    error_code: str | None,
) -> None:
    existing = (
        session.query(ExternalPostMetricSnapshot)
        .filter(ExternalPostMetricSnapshot.external_post_id == post.id)
        .first()
    )

    total_interactions = reading.total_interactions if reading else None
    reach = reading.reach if reading else None
    engagement_rate = None
    if total_interactions is not None and reach:
        engagement_rate = round(total_interactions / reach, 4)

    if existing:
        existing.collected_at = datetime.now(UTC)
        existing.reach = reading.reach if reading else None
        existing.views = reading.views if reading else None
        existing.likes = reading.likes if reading else None
        existing.comments = reading.comments if reading else None
        existing.saves = reading.saves if reading else None
        existing.shares = reading.shares if reading else None
        existing.total_interactions = total_interactions
        existing.engagement_rate = engagement_rate
        existing.raw_payload = reading.raw if reading else None
        existing.collection_status = reading.status if reading else ExternalPostCollectionStatus.error
        existing.error_code = error_code
        return

    session.add(
        ExternalPostMetricSnapshot(
            external_post_id=post.id,
            workspace_id=post.workspace_id,
            reach=reading.reach if reading else None,
            views=reading.views if reading else None,
            likes=reading.likes if reading else None,
            comments=reading.comments if reading else None,
            saves=reading.saves if reading else None,
            shares=reading.shares if reading else None,
            total_interactions=total_interactions,
            engagement_rate=engagement_rate,
            raw_payload=reading.raw if reading else None,
            collection_status=reading.status if reading else ExternalPostCollectionStatus.error,
            error_code=error_code,
        )
    )


@injectable
class ExternalPostsSyncWorkerHandler(WorkerHandler):
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow

    def handle(self, payload: dict[str, Any]) -> None:
        if not instagram_insights_scope_enabled():
            logger.info("external_posts_sync: instagram insights scope disabled in this stage — skipping")
            return

        social_account_id = uuid.UUID(payload["social_account_id"])
        force_refresh_metrics = bool(payload.get("force_refresh_metrics", False))

        with self.uow as session:
            account = _resolve_active_account(session, social_account_id)
            if account is None or account.platform != "instagram":
                logger.warning(
                    "No active instagram social account for id=%s — skipping sync", social_account_id
                )
                return

            provider = get_insights_provider(account.platform)
            if provider is None:
                return

            access_token = decrypt(account.access_token)

            try:
                media_items = asyncio.run(
                    provider.list_recent_media(account.external_id, access_token, limit=_MEDIA_LIMIT)
                )
            except InstagramRateLimitError:
                logger.warning(
                    "Rate limited listing media for social_account=%s — aborting sync", social_account_id
                )
                return
            except Exception:
                logger.exception("Failed to list media for social_account=%s", social_account_id)
                return

            synced_posts: list[ExternalPost] = []
            for item in media_items:
                product_type = item.get("media_product_type")
                if product_type is not None and product_type not in _ELIGIBLE_MEDIA_PRODUCT_TYPES:
                    continue
                post = _upsert_external_post(session, account, item)
                if post is not None:
                    synced_posts.append(post)

            if force_refresh_metrics:
                targets = synced_posts
            else:
                targets = [p for p in synced_posts if not _has_ok_snapshot(session, p.id)]

            for post in targets:
                try:
                    reading = asyncio.run(
                        provider.fetch_post_metrics(post.external_post_id, access_token)
                    )
                except InstagramRateLimitError:
                    logger.warning(
                        "Rate limited collecting metrics for external_post=%s — stopping batch early",
                        post.id,
                    )
                    break
                except Exception:
                    logger.exception("Failed to fetch metrics for external_post=%s", post.id)
                    _upsert_metric_snapshot(session, post, None, "error")
                    continue

                _upsert_metric_snapshot(session, post, reading, reading.error_code)
                time.sleep(_INTER_CALL_DELAY_SECONDS)

            account.external_posts_synced_at = datetime.now(UTC)
