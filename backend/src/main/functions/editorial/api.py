"""api.py — Lambda única do domínio editorial (planejamento mensal de conteúdo).

Routes:
  GET  /workspaces/{workspace_id}/editorial-plans
  GET  /workspaces/{workspace_id}/editorial-plans/unseen
  GET  /editorial-plans/{plan_id}
  POST /editorial-plans/{plan_id}/mark-seen
  POST /editorial-plan-items/{item_id}/approve
  POST /editorial-plan-items/{item_id}/reject
  POST /editorial-plans/{plan_id}/replan
"""

from __future__ import annotations

import src.application.controllers.editorial.editorial_controllers  # noqa: F401
import src.application.usecases.editorial.item_usecases  # noqa: F401
import src.application.usecases.editorial.list_and_detail_usecases  # noqa: F401
import src.application.usecases.editorial.replan_usecase  # noqa: F401
import src.infra.database.repositories.editorial_repository  # noqa: F401
import src.infra.database.uow.unit_of_work  # noqa: F401
import src.shared.config.app_config  # noqa: F401
from src.application.controllers.editorial.editorial_controllers import (
    ApproveItemController,
    GetPlanController,
    ListPlansController,
    MarkSeenController,
    RejectItemController,
    ReplanPlanController,
    UnseenPlanController,
)
from src.infra.database.session import init_session_factory
from src.main.adapters.lambda_router_adapter import Route, lambda_router_adapter
from src.shared.config.env import DATABASE_URL

init_session_factory(DATABASE_URL)

ROUTES = [
    Route("GET", "/workspaces/{workspace_id}/editorial-plans", ListPlansController),
    Route("GET", "/workspaces/{workspace_id}/editorial-plans/unseen", UnseenPlanController),
    Route("GET", "/editorial-plans/{plan_id}", GetPlanController),
    Route("POST", "/editorial-plans/{plan_id}/mark-seen", MarkSeenController),
    Route("POST", "/editorial-plan-items/{item_id}/approve", ApproveItemController),
    Route("POST", "/editorial-plan-items/{item_id}/reject", RejectItemController),
    Route("POST", "/editorial-plans/{plan_id}/replan", ReplanPlanController),
]

handler = lambda_router_adapter(ROUTES)
