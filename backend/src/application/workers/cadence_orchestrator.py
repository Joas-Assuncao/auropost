"""Worker agendado — o único cron recorrente do sistema.

Roda numa agenda (ver sls/functions/insights.yml) e só faz query + fan-out,
nunca trabalho pesado:

1. Coleta de métricas — agrupa publicações com snapshot de métrica vencido,
   por conta social, e despacha insights_collect_worker.
2. Replanejamento mensal — despacha editorial_plan_worker para workspaces
   cujo plano ativo está perto de expirar.
3. Alerta de fila vazia — envia e-mail para workspaces com pouco conteúdo
   planejado.
"""
from __future__ import annotations

import logging
import os
import uuid
from collections import defaultdict
from datetime import UTC, datetime, timedelta
from typing import Any

from src.application.contracts.worker_handler import WorkerHandler
from src.infra.database.models.legacy.content import (
    ContentPublication,
    PublicationStatus,
)
from src.infra.database.models.legacy.editorial import EditorialPlan, EditorialPlanItem
from src.infra.database.models.legacy.organization import OnboardingProfile, Workspace
from src.infra.database.models.legacy.social import SocialAccount
from src.infra.database.models.legacy.user import OrganizationUser, User
from src.infra.database.session import session_scope
from src.infra.gateways.email.sender import send_queue_empty
from src.infra.gateways.jobs.base import WorkerKey
from src.infra.gateways.jobs.factory import get_worker_dispatcher
from src.kernel.di.injectable import injectable

logger = logging.getLogger(__name__)

_MAX_FANOUT = int(os.environ.get("CADENCE_MAX_FANOUT", "200"))
_MAX_COLLECT_ATTEMPTS = 3
_WINDOWS: list[tuple[str, timedelta]] = [
    ("d1", timedelta(hours=24)),
    ("d7", timedelta(days=7)),
    ("d30", timedelta(days=30)),
]
_QUEUE_LOOKAHEAD_DAYS = 7
_QUEUE_MIN_ITEMS = 3
_QUEUE_ALERT_THROTTLE = timedelta(days=7)
_REPLAN_LEAD_DAYS = 3


def _collect_due_windows(session, now: datetime) -> dict[uuid.UUID, list[dict]]:
    """Return {social_account_id: [{"publication_id", "window_key"}, ...]}."""
    from src.infra.database.models.legacy.insights import (  # noqa: PLC0415
        MetricCollectionStatus,
        PublicationMetricSnapshot,
    )

    by_account: dict[uuid.UUID, list[dict]] = defaultdict(list)
    dispatched = 0

    publications = (
        session.query(ContentPublication)
        .filter(
            ContentPublication.status == PublicationStatus.published,
            ContentPublication.external_post_id.isnot(None),
            ContentPublication.social_account_id.isnot(None),
            ContentPublication.published_at.isnot(None),
        )
        .order_by(ContentPublication.published_at.asc())
        .all()
    )

    for pub in publications:
        if dispatched >= _MAX_FANOUT:
            break
        for window_key, due_after in _WINDOWS:
            if pub.published_at + due_after > now:
                continue
            snapshot = (
                session.query(PublicationMetricSnapshot)
                .filter(
                    PublicationMetricSnapshot.publication_id == pub.id,
                    PublicationMetricSnapshot.window_key == window_key,
                )
                .first()
            )
            if snapshot is not None:
                if snapshot.collection_status == MetricCollectionStatus.ok:
                    continue
                if snapshot.attempt_count >= _MAX_COLLECT_ATTEMPTS:
                    continue
            by_account[pub.social_account_id].append(
                {"publication_id": str(pub.id), "window_key": window_key}
            )
            dispatched += 1
            if dispatched >= _MAX_FANOUT:
                break

    return by_account


def _run_metric_collection(session, dispatcher, now: datetime) -> int:
    by_account = _collect_due_windows(session, now)
    for social_account_id, items in by_account.items():
        account = session.query(SocialAccount).filter(SocialAccount.id == social_account_id).first()
        if account is None or account.deleted_at is not None:
            continue
        dispatcher.dispatch(
            WorkerKey.insights_collect,
            {"social_account_id": str(social_account_id), "publications": items},
        )
    return len(by_account)


def _run_replanning(session, dispatcher, now: datetime) -> int:
    today = now.date()
    lead_cutoff = today + timedelta(days=_REPLAN_LEAD_DAYS)
    dispatched = 0

    workspaces = (
        session.query(Workspace)
        .join(OnboardingProfile, OnboardingProfile.workspace_id == Workspace.id)
        .filter(
            Workspace.deleted_at.is_(None),
            Workspace.onboarding_completed_at.isnot(None),
        )
        .all()
    )

    for workspace in workspaces:
        if dispatched >= _MAX_FANOUT:
            break
        has_publishable = (
            session.query(SocialAccount)
            .filter(
                SocialAccount.workspace_id == workspace.id,
                SocialAccount.platform.in_(["instagram", "linkedin"]),
                SocialAccount.deleted_at.is_(None),
            )
            .count()
            > 0
        )
        if not has_publishable:
            continue

        active_plan = (
            session.query(EditorialPlan)
            .filter(
                EditorialPlan.workspace_id == workspace.id,
                EditorialPlan.status.in_(["generating", "ready"]),
                EditorialPlan.period_end >= today,
            )
            .order_by(EditorialPlan.period_end.desc())
            .first()
        )
        if active_plan is not None and active_plan.period_end > lead_cutoff:
            continue  # still has enough runway

        dispatcher.dispatch(WorkerKey.editorial_plan, {"workspace_id": str(workspace.id)})
        dispatched += 1

    return dispatched


def _run_queue_alerts(session, now: datetime) -> int:
    today = now.date()
    horizon = today + timedelta(days=_QUEUE_LOOKAHEAD_DAYS)
    sent = 0

    workspaces = (
        session.query(Workspace)
        .filter(Workspace.deleted_at.is_(None), Workspace.onboarding_completed_at.isnot(None))
        .all()
    )

    for workspace in workspaces:
        if sent >= _MAX_FANOUT:
            break
        pending_count = (
            session.query(EditorialPlanItem)
            .join(EditorialPlan, EditorialPlan.id == EditorialPlanItem.plan_id)
            .filter(
                EditorialPlan.workspace_id == workspace.id,
                EditorialPlanItem.approval_status != "rejected",
                EditorialPlanItem.planned_date >= today,
                EditorialPlanItem.planned_date <= horizon,
            )
            .count()
        )
        if pending_count >= _QUEUE_MIN_ITEMS:
            continue
        if workspace.queue_alert_sent_at is not None and (
            now - workspace.queue_alert_sent_at
        ) < _QUEUE_ALERT_THROTTLE:
            continue

        _send_queue_empty_alert(session, workspace, pending_count)
        workspace.queue_alert_sent_at = now
        sent += 1

    return sent


def _send_queue_empty_alert(session, workspace: Workspace, days_remaining: int) -> None:
    members = (
        session.query(OrganizationUser)
        .filter(
            OrganizationUser.organization_id == workspace.organization_id,
            OrganizationUser.role.in_(["owner", "manager"]),
        )
        .all()
    )
    frontend_url = os.environ.get("FRONTEND_URL", "https://app.auropost.com")
    workspace_url = f"{frontend_url}/workspaces/{workspace.id}/planning"

    for member in members:
        user = session.query(User).filter(User.id == member.user_id).first()
        if user and user.email and "@auropost.internal" not in user.email:
            try:
                send_queue_empty(
                    to_email=user.email,
                    workspace_name=workspace.name,
                    workspace_url=workspace_url,
                    days_remaining=days_remaining,
                )
            except Exception:
                logger.exception("Failed to send queue-empty alert for workspace %s", workspace.id)


@injectable
class CadenceOrchestratorHandler(WorkerHandler):
    def handle(self, payload: dict[str, Any]) -> None:  # noqa: ARG002
        now = datetime.now(UTC)
        dispatcher = get_worker_dispatcher()

        with session_scope() as session:
            n_collect = _run_metric_collection(session, dispatcher, now)
            logger.info("cadence_orchestrator: dispatched metric collection for %s accounts", n_collect)

        with session_scope() as session:
            n_replan = _run_replanning(session, dispatcher, now)
            logger.info("cadence_orchestrator: dispatched replanning for %s workspaces", n_replan)

        with session_scope() as session:
            n_alerts = _run_queue_alerts(session, now)
            logger.info("cadence_orchestrator: sent %s queue-empty alerts", n_alerts)
