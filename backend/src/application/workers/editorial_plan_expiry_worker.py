"""Worker agendado (cron semanal) — expira planos editoriais vencidos e rejeita itens pendentes."""

from __future__ import annotations

import logging
from datetime import UTC, datetime
from typing import Any

from src.application.contracts.worker_handler import WorkerHandler
from src.infra.database.models.legacy.editorial import (
    EditorialItemApprovalStatus,
    EditorialPlan,
    EditorialPlanStatus,
)
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable

logger = logging.getLogger(__name__)


@injectable
class EditorialPlanExpiryWorkerHandler(WorkerHandler):
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow

    def handle(self, payload: dict[str, Any]) -> None:  # noqa: ARG002
        logger.info("editorial plan expiry worker triggered")

        try:
            today = datetime.now(UTC).date()

            with self.uow as session:
                plans = (
                    session.query(EditorialPlan)
                    .filter(
                        EditorialPlan.status.in_([
                            EditorialPlanStatus.pending,
                            EditorialPlanStatus.generating,
                            EditorialPlanStatus.ready,
                        ]),
                        EditorialPlan.period_end < today,
                    )
                    .all()
                )

                expired_items = 0
                for plan in plans:
                    plan.status = EditorialPlanStatus.expired
                    for item in plan.items:
                        if item.approval_status == EditorialItemApprovalStatus.pending:
                            item.approval_status = EditorialItemApprovalStatus.rejected
                            expired_items += 1

                logger.info(
                    "editorial plan expiry worker expired %d plan(s) and %d pending item(s)",
                    len(plans),
                    expired_items,
                )

        except Exception:
            logger.exception("unexpected error in editorial plan expiry worker")
