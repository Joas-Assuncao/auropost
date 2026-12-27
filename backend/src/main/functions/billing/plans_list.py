"""plans_list.py — entry point Lambda para GET /billing/plans."""

from __future__ import annotations

import src.application.controllers.billing.list_plans_controller  # noqa: F401
import src.application.usecases.billing.list_plans_usecase  # noqa: F401
import src.infra.database.repositories.billing_plan_repository  # noqa: F401
import src.shared.config.app_config  # noqa: F401
from src.application.controllers.billing.list_plans_controller import (
    ListPlansController,
)
from src.infra.database.session import init_session_factory
from src.main.adapters.lambda_http_adapter import lambda_http_adapter
from src.shared.config.env import DATABASE_URL

init_session_factory(DATABASE_URL)

handler = lambda_http_adapter(ListPlansController)
