"""reminder_worker.py — entry point Lambda para o worker de lembrete de aprovação (invoke assíncrono)."""

from __future__ import annotations

import src.application.workers.approval_reminder_worker  # noqa: F401
import src.infra.database.uow.unit_of_work  # noqa: F401
import src.shared.config.app_config  # noqa: F401
from src.application.workers.approval_reminder_worker import (
    ApprovalReminderWorkerHandler,
)
from src.infra.database.session import init_session_factory
from src.main.adapters.lambda_worker_adapter import lambda_worker_adapter
from src.shared.config.env import DATABASE_URL

init_session_factory(DATABASE_URL)

handler = lambda_worker_adapter(ApprovalReminderWorkerHandler)
