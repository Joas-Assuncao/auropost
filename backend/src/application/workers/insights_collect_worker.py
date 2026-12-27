"""Worker assíncrono — coleta métricas de um lote de publicações de uma conta social.

Invocado via `WorkerDispatcherPort` pelo `cadence_orchestrator`.

Payload: {
    "social_account_id": "<uuid>",
    "publications": [{"publication_id": "<uuid>", "window_key": "d1"}, ...],
}
"""
from __future__ import annotations

import asyncio
import json
import logging
import os
import time
import uuid
from datetime import UTC, datetime
from typing import Any

from src.application.contracts.worker_handler import WorkerHandler
from src.infra.database.models.legacy.content import ContentPublication
from src.infra.database.models.legacy.insights import (
    MetricCollectionStatus,
    PublicationMetricSnapshot,
)
from src.infra.database.models.legacy.organization import Workspace
from src.infra.database.models.legacy.social import SocialAccount
from src.infra.database.models.legacy.user import OrganizationUser, User
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.infra.gateways.crypto.token_cipher import decrypt
from src.infra.gateways.email.sender import send_reconnect_required
from src.infra.gateways.insights.base import MetricReading
from src.infra.gateways.insights.factory import get_insights_provider
from src.infra.gateways.insights.instagram_adapter import InstagramRateLimitError
from src.kernel.di.injectable import injectable

logger = logging.getLogger(__name__)

_ALERT_THROTTLE_SECONDS = 7 * 24 * 3600
_INTER_CALL_DELAY_SECONDS = 0.3


def _resolve_active_account(session, social_account_id: uuid.UUID) -> SocialAccount | None:
    account = session.query(SocialAccount).filter(SocialAccount.id == social_account_id).first()
    if account is None:
        return None
    if account.deleted_at is None:
        return account
    # account was reconnected between dispatch and execution — resolve the live row
    return (
        session.query(SocialAccount)
        .filter(
            SocialAccount.workspace_id == account.workspace_id,
            SocialAccount.platform == account.platform,
            SocialAccount.deleted_at.is_(None),
        )
        .first()
    )


def _upsert_snapshot(
    session,
    publication_id: uuid.UUID,
    workspace_id: uuid.UUID,
    platform: str,
    window_key: str,
    reading: MetricReading | None,
    error_code: str | None,
) -> None:
    existing = (
        session.query(PublicationMetricSnapshot)
        .filter(
            PublicationMetricSnapshot.publication_id == publication_id,
            PublicationMetricSnapshot.window_key == window_key,
        )
        .first()
    )
    if existing and existing.collection_status == MetricCollectionStatus.ok:
        return  # already collected successfully — nothing to do

    total_interactions = reading.total_interactions if reading else None
    reach = reading.reach if reading else None
    engagement_rate = None
    if total_interactions is not None and reach:
        engagement_rate = round(total_interactions / reach, 4)

    if existing:
        existing.collected_at = datetime.now(UTC)
        existing.reach = reading.reach if reading else existing.reach
        existing.views = reading.views if reading else existing.views
        existing.likes = reading.likes if reading else existing.likes
        existing.comments = reading.comments if reading else existing.comments
        existing.saves = reading.saves if reading else existing.saves
        existing.shares = reading.shares if reading else existing.shares
        existing.total_interactions = total_interactions if total_interactions is not None else existing.total_interactions
        existing.engagement_rate = engagement_rate if engagement_rate is not None else existing.engagement_rate
        existing.raw_payload = reading.raw if reading else existing.raw_payload
        existing.collection_status = reading.status if reading else MetricCollectionStatus.error
        existing.error_code = error_code
        existing.attempt_count = existing.attempt_count + 1
        return

    session.add(
        PublicationMetricSnapshot(
            publication_id=publication_id,
            workspace_id=workspace_id,
            platform=platform,
            window_key=window_key,
            reach=reading.reach if reading else None,
            views=reading.views if reading else None,
            likes=reading.likes if reading else None,
            comments=reading.comments if reading else None,
            saves=reading.saves if reading else None,
            shares=reading.shares if reading else None,
            total_interactions=total_interactions,
            engagement_rate=engagement_rate,
            raw_payload=reading.raw if reading else None,
            collection_status=reading.status if reading else MetricCollectionStatus.error,
            error_code=error_code,
            attempt_count=1,
        )
    )


def _maybe_send_reconnect_alert(session, account: SocialAccount) -> None:
    now = datetime.now(UTC)
    if account.alert_sent_at is not None:
        elapsed = (now - account.alert_sent_at).total_seconds()
        if elapsed < _ALERT_THROTTLE_SECONDS:
            return

    workspace = session.query(Workspace).filter(Workspace.id == account.workspace_id).first()
    if not workspace:
        return

    members = (
        session.query(OrganizationUser)
        .filter(
            OrganizationUser.organization_id == workspace.organization_id,
            OrganizationUser.role.in_(["owner", "manager"]),
        )
        .all()
    )
    frontend_url = os.environ.get("FRONTEND_URL", "https://app.auropost.com")
    connect_url = f"{frontend_url}/workspaces/{workspace.id}/integrations"

    for member in members:
        user = session.query(User).filter(User.id == member.user_id).first()
        if user and user.email and "@auropost.internal" not in user.email:
            try:
                send_reconnect_required(
                    to_email=user.email,
                    workspace_name=workspace.name,
                    platform_label=account.platform,
                    connect_url=connect_url,
                )
            except Exception:
                logger.exception("Failed to send reconnect alert for account %s", account.id)

    account.alert_sent_at = now


@injectable
class InsightsCollectWorkerHandler(WorkerHandler):
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow

    def handle(self, payload: dict[str, Any]) -> None:
        social_account_id = uuid.UUID(payload["social_account_id"])
        publications = payload.get("publications", [])
        if not publications:
            return

        with self.uow as session:
            account = _resolve_active_account(session, social_account_id)
            if account is None:
                logger.warning("No active social account for id=%s — skipping batch", social_account_id)
                return

            insights_provider = get_insights_provider(account.platform)
            if insights_provider is None:
                unsupported = MetricReading(status=MetricCollectionStatus.unsupported)
                for item in publications:
                    _upsert_snapshot(
                        session,
                        uuid.UUID(item["publication_id"]),
                        account.workspace_id,
                        account.platform,
                        item["window_key"],
                        unsupported,
                        None,
                    )
                return

            if account.token_expires_at is not None and account.token_expires_at < datetime.now(UTC):
                for item in publications:
                    _upsert_snapshot(
                        session, uuid.UUID(item["publication_id"]), account.workspace_id,
                        account.platform, item["window_key"], None, "token_expired",
                    )
                _maybe_send_reconnect_alert(session, account)
                return

            granted_scopes: set[str] = set()
            if account.scopes:
                try:
                    granted_scopes = set(json.loads(account.scopes))
                except (json.JSONDecodeError, TypeError):
                    granted_scopes = set()

            if not set(insights_provider.required_scopes).issubset(granted_scopes):
                for item in publications:
                    _upsert_snapshot(
                        session, uuid.UUID(item["publication_id"]), account.workspace_id,
                        account.platform, item["window_key"], None, "insufficient_scope",
                    )
                _maybe_send_reconnect_alert(session, account)
                return

            access_token = decrypt(account.access_token)

            for item in publications:
                publication_id = uuid.UUID(item["publication_id"])
                window_key = item["window_key"]

                publication = (
                    session.query(ContentPublication)
                    .filter(ContentPublication.id == publication_id)
                    .first()
                )
                if publication is None or not publication.external_post_id:
                    continue

                existing_snapshot = (
                    session.query(PublicationMetricSnapshot)
                    .filter(
                        PublicationMetricSnapshot.publication_id == publication_id,
                        PublicationMetricSnapshot.window_key == window_key,
                    )
                    .first()
                )
                if existing_snapshot is not None and existing_snapshot.collection_status == MetricCollectionStatus.ok:
                    continue

                try:
                    reading = asyncio.run(
                        insights_provider.fetch_post_metrics(publication.external_post_id, access_token)
                    )
                except InstagramRateLimitError:
                    logger.warning(
                        "Rate limited collecting insights for publication=%s — stopping batch early",
                        publication_id,
                    )
                    break
                except Exception:
                    logger.exception("Failed to fetch insights for publication=%s", publication_id)
                    _upsert_snapshot(
                        session, publication_id, account.workspace_id, account.platform, window_key, None, "error",
                    )
                    continue

                if reading.status == "error" and reading.error_code == "media_not_found":
                    _upsert_snapshot(session, publication_id, account.workspace_id, account.platform, window_key, reading, "media_not_found")
                    existing = (
                        session.query(PublicationMetricSnapshot)
                        .filter(
                            PublicationMetricSnapshot.publication_id == publication_id,
                            PublicationMetricSnapshot.window_key == window_key,
                        )
                        .first()
                    )
                    if existing:
                        existing.attempt_count = 99
                    continue

                _upsert_snapshot(session, publication_id, account.workspace_id, account.platform, window_key, reading, reading.error_code)
                time.sleep(_INTER_CALL_DELAY_SECONDS)
