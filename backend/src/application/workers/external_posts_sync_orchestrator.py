"""Cron diário — dispara o refresh mensal de posts externos do Instagram.

Roda numa agenda própria (ver sls/functions/external_posts_sync.yml), separada
do `cadence_orchestrator` horário por decisão explícita de custo (banco Neon
serverless cobrado por uso de compute — não vale rodar essa checagem de hora
em hora).

Seleciona contas Instagram ativas cujo `external_posts_synced_at` nunca rodou
ou venceu (> 30 dias) e despacha `external_posts_sync_worker` em modo refresh
(`force_refresh_metrics=True`).
"""
from __future__ import annotations

import logging
from datetime import UTC, datetime, timedelta
from typing import Any

from src.application.contracts.worker_handler import WorkerHandler
from src.infra.database.models.legacy.social import SocialAccount
from src.infra.database.session import session_scope
from src.infra.gateways.jobs.base import WorkerKey
from src.infra.gateways.jobs.factory import get_worker_dispatcher
from src.infra.gateways.social.config import instagram_insights_scope_enabled
from src.kernel.di.injectable import injectable

logger = logging.getLogger(__name__)

_SYNC_INTERVAL_DAYS = 30


def _select_due_accounts(session, now: datetime) -> list[SocialAccount]:
    cutoff = now - timedelta(days=_SYNC_INTERVAL_DAYS)
    return (
        session.query(SocialAccount)
        .filter(
            SocialAccount.platform == "instagram",
            SocialAccount.deleted_at.is_(None),
        )
        .filter(
            (SocialAccount.external_posts_synced_at.is_(None))
            | (SocialAccount.external_posts_synced_at <= cutoff)
        )
        .all()
    )


@injectable
class ExternalPostsSyncOrchestratorHandler(WorkerHandler):
    def handle(self, payload: dict[str, Any]) -> None:  # noqa: ARG002
        if not instagram_insights_scope_enabled():
            logger.info("external_posts_sync_orchestrator: instagram insights scope disabled — skipping")
            return

        now = datetime.now(UTC)
        dispatcher = get_worker_dispatcher()

        with session_scope() as session:
            accounts = _select_due_accounts(session, now)
            for account in accounts:
                dispatcher.dispatch(
                    WorkerKey.external_posts_sync,
                    {"social_account_id": str(account.id), "force_refresh_metrics": True},
                )
            logger.info("external_posts_sync_orchestrator: dispatched sync for %s accounts", len(accounts))
