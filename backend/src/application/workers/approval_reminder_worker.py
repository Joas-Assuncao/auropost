"""Worker assíncrono — envia e-mails de lembrete (24h/48h) para aprovadores pendentes."""

from __future__ import annotations

import logging
import os
import uuid
from typing import Any

from src.application.contracts.worker_handler import WorkerHandler
from src.infra.database.models.legacy.content import (
    ApprovalEvent,
    ContentApprover,
    ContentPublication,
    PublicationStatus,
)
from src.infra.database.models.legacy.user import User
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.infra.gateways.email.sender import send_approval_reminder
from src.kernel.di.injectable import injectable

logger = logging.getLogger(__name__)

_FRONTEND_URL = os.environ.get("FRONTEND_URL", "https://app.auropost.com")


@injectable
class ApprovalReminderWorkerHandler(WorkerHandler):
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow

    def handle(self, payload: dict[str, Any]) -> None:
        publication_id = uuid.UUID(payload["publication_id"])
        kind = payload["kind"]
        logger.info("approval reminder worker triggered for publication_id=%s kind=%s", publication_id, kind)

        try:
            with self.uow as session:
                publication = (
                    session.query(ContentPublication)
                    .filter(ContentPublication.id == publication_id)
                    .first()
                )

                if publication is None:
                    logger.warning("publication %s not found, skipping reminder", publication_id)
                    return

                if publication.status != PublicationStatus.pending_approval:
                    logger.info(
                        "publication %s status is '%s', skipping reminder (already decided)",
                        publication_id,
                        publication.status,
                    )
                    return

                content = publication.content
                workspace = content.workspace
                schedule_url = f"{_FRONTEND_URL}/workspaces/{content.workspace_id}/schedules/{publication_id}"

                approvers = (
                    session.query(ContentApprover)
                    .filter(ContentApprover.publication_id == publication_id)
                    .all()
                )

                for approver in approvers:
                    user = session.query(User).filter(User.id == approver.user_id).first()
                    if user and user.email and "@auropost.internal" not in user.email:
                        try:
                            send_approval_reminder(
                                to_email=user.email,
                                approver_name=user.name,
                                content_title=content.title,
                                schedule_url=schedule_url,
                                kind=kind,
                            )
                        except Exception:
                            logger.exception(
                                "failed to send reminder email to %s for publication %s",
                                user.email, publication_id,
                            )

                session.add(
                    ApprovalEvent(
                        publication_id=publication_id,
                        actor_type="system",
                        event_type=f"reminder_{kind}",
                    )
                )

                logger.info(
                    "approval reminder sent for publication %s kind=%s workspace=%s",
                    publication_id, kind, workspace.name,
                )

        except Exception:
            logger.exception("unexpected error in approval reminder worker for publication %s", publication_id)
