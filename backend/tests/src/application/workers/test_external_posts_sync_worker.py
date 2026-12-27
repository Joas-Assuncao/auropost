from __future__ import annotations

import uuid
from unittest.mock import AsyncMock, MagicMock, patch

from src.application.workers.external_posts_sync_worker import (
    ExternalPostsSyncWorkerHandler,
)
from src.infra.gateways.insights.base import MetricReading
from src.infra.gateways.insights.instagram_adapter import InstagramRateLimitError

_MODULE = "src.application.workers.external_posts_sync_worker"


def _make_account(account_id=None, workspace_id=None, platform="instagram", deleted_at=None):
    account = MagicMock()
    account.id = account_id or uuid.uuid4()
    account.workspace_id = workspace_id or uuid.uuid4()
    account.platform = platform
    account.deleted_at = deleted_at
    account.external_id = "ig-user-1"
    account.access_token = "encrypted-token"
    account.external_posts_synced_at = None
    return account


def _make_uow(account, existing_post=None, existing_snapshot=None):
    session = MagicMock()
    session.add = MagicMock()

    def query_side_effect(model):
        m = MagicMock()
        model_name = getattr(model, "__name__", str(model))
        if model_name == "SocialAccount":
            m.filter.return_value.first.return_value = account
        elif model_name == "ExternalPost":
            m.filter.return_value.first.return_value = existing_post
        elif model_name == "ExternalPostMetricSnapshot":
            m.filter.return_value.first.return_value = existing_snapshot
        else:
            m.filter.return_value.first.return_value = None
        return m

    session.query.side_effect = query_side_effect
    uow = MagicMock()
    uow.__enter__ = MagicMock(return_value=session)
    uow.__exit__ = MagicMock(return_value=False)
    return uow, session


class TestExternalPostsSyncWorkerHandler:
    def test_skips_when_insights_scope_disabled(self):
        uow = MagicMock()

        with patch(f"{_MODULE}.instagram_insights_scope_enabled", return_value=False):
            ExternalPostsSyncWorkerHandler(uow).handle(
                {"social_account_id": str(uuid.uuid4()), "force_refresh_metrics": False}
            )

        uow.__enter__.assert_not_called()

    def test_skips_when_no_active_instagram_account(self):
        uow, _session = _make_uow(None)

        with patch(f"{_MODULE}.instagram_insights_scope_enabled", return_value=True):
            ExternalPostsSyncWorkerHandler(uow).handle(
                {"social_account_id": str(uuid.uuid4()), "force_refresh_metrics": False}
            )

    def test_imports_eligible_media_and_fetches_metrics_for_new_posts(self):
        account = _make_account()
        uow, session = _make_uow(account)

        media = [
            {"id": "post-1", "media_product_type": "FEED", "permalink": "https://x/1", "timestamp": "2024-01-01T10:00:00+0000"},
            {"id": "post-2", "media_product_type": "STORY"},
            {"id": "post-3"},
        ]
        provider = MagicMock()
        provider.list_recent_media = AsyncMock(return_value=media)
        provider.fetch_post_metrics = AsyncMock(
            return_value=MetricReading(status="ok", reach=100, total_interactions=10)
        )

        with patch(f"{_MODULE}.instagram_insights_scope_enabled", return_value=True), \
                patch(f"{_MODULE}.get_insights_provider", return_value=provider), \
                patch(f"{_MODULE}.decrypt", return_value="plain-token"):
            ExternalPostsSyncWorkerHandler(uow).handle(
                {"social_account_id": str(account.id), "force_refresh_metrics": False}
            )

        added_models = [call.args[0].__class__.__name__ for call in session.add.call_args_list]
        assert added_models.count("ExternalPost") == 2
        assert added_models.count("ExternalPostMetricSnapshot") == 2
        assert provider.fetch_post_metrics.await_count == 2
        assert account.external_posts_synced_at is not None

    def test_skips_metrics_for_posts_with_ok_snapshot_when_not_forcing_refresh(self):
        account = _make_account()
        existing_post = MagicMock()
        existing_post.id = uuid.uuid4()
        existing_snapshot = MagicMock(collection_status="ok")
        uow, session = _make_uow(account, existing_post=existing_post, existing_snapshot=existing_snapshot)

        media = [{"id": "post-1", "media_product_type": "FEED"}]
        provider = MagicMock()
        provider.list_recent_media = AsyncMock(return_value=media)
        provider.fetch_post_metrics = AsyncMock()

        with patch(f"{_MODULE}.instagram_insights_scope_enabled", return_value=True), \
                patch(f"{_MODULE}.get_insights_provider", return_value=provider), \
                patch(f"{_MODULE}.decrypt", return_value="plain-token"):
            ExternalPostsSyncWorkerHandler(uow).handle(
                {"social_account_id": str(account.id), "force_refresh_metrics": False}
            )

        provider.fetch_post_metrics.assert_not_awaited()

    def test_force_refresh_fetches_metrics_even_with_ok_snapshot(self):
        account = _make_account()
        existing_post = MagicMock()
        existing_post.id = uuid.uuid4()
        existing_snapshot = MagicMock(collection_status="ok")
        uow, session = _make_uow(account, existing_post=existing_post, existing_snapshot=existing_snapshot)

        media = [{"id": "post-1", "media_product_type": "FEED"}]
        provider = MagicMock()
        provider.list_recent_media = AsyncMock(return_value=media)
        provider.fetch_post_metrics = AsyncMock(return_value=MetricReading(status="ok", reach=100))

        with patch(f"{_MODULE}.instagram_insights_scope_enabled", return_value=True), \
                patch(f"{_MODULE}.get_insights_provider", return_value=provider), \
                patch(f"{_MODULE}.decrypt", return_value="plain-token"):
            ExternalPostsSyncWorkerHandler(uow).handle(
                {"social_account_id": str(account.id), "force_refresh_metrics": True}
            )

        provider.fetch_post_metrics.assert_awaited_once()

    def test_rate_limit_stops_batch_without_raising(self):
        account = _make_account()
        uow, session = _make_uow(account)

        media = [
            {"id": "post-1", "media_product_type": "FEED"},
            {"id": "post-2", "media_product_type": "FEED"},
        ]
        provider = MagicMock()
        provider.list_recent_media = AsyncMock(return_value=media)
        provider.fetch_post_metrics = AsyncMock(side_effect=InstagramRateLimitError("rate limited"))

        with patch(f"{_MODULE}.instagram_insights_scope_enabled", return_value=True), \
                patch(f"{_MODULE}.get_insights_provider", return_value=provider), \
                patch(f"{_MODULE}.decrypt", return_value="plain-token"):
            ExternalPostsSyncWorkerHandler(uow).handle(
                {"social_account_id": str(account.id), "force_refresh_metrics": False}
            )

        assert account.external_posts_synced_at is not None

    def test_rate_limit_listing_media_aborts_without_raising(self):
        account = _make_account()
        uow, session = _make_uow(account)

        provider = MagicMock()
        provider.list_recent_media = AsyncMock(side_effect=InstagramRateLimitError("rate limited"))

        with patch(f"{_MODULE}.instagram_insights_scope_enabled", return_value=True), \
                patch(f"{_MODULE}.get_insights_provider", return_value=provider), \
                patch(f"{_MODULE}.decrypt", return_value="plain-token"):
            ExternalPostsSyncWorkerHandler(uow).handle(
                {"social_account_id": str(account.id), "force_refresh_metrics": False}
            )

        assert account.external_posts_synced_at is None
