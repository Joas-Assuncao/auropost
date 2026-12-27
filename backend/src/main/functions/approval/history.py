"""history.py — entry point Lambda para GET /schedules/{schedule_id}/events."""

from __future__ import annotations

import src.application.controllers.approval.get_approval_history_controller  # noqa: F401
import src.application.usecases.approval.get_approval_history_usecase  # noqa: F401
import src.infra.database.repositories.approval_repository  # noqa: F401
import src.infra.database.uow.unit_of_work  # noqa: F401
import src.shared.config.app_config  # noqa: F401
from src.application.controllers.approval.get_approval_history_controller import (
    GetApprovalHistoryController,
)
from src.infra.database.session import init_session_factory
from src.main.adapters.lambda_http_adapter import lambda_http_adapter
from src.shared.config.env import DATABASE_URL

init_session_factory(DATABASE_URL)

handler = lambda_http_adapter(GetApprovalHistoryController)
