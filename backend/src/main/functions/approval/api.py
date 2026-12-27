"""api.py — Lambda única do domínio approval (+ magic links externos).

Routes:
  POST   /schedules/{schedule_id}/approvers
  GET    /schedules/{schedule_id}/approvers
  GET    /schedules/{schedule_id}/events
  POST   /schedules/{schedule_id}/external-links
  DELETE /schedules/{schedule_id}/external-links/{link_id}
  GET    /external/approval/{token}            (público)
  POST   /external/approval/{token}/decide     (público)
"""

from __future__ import annotations

import src.application.controllers.approval.assign_approvers_controller  # noqa: F401
import src.application.controllers.external_link.mutation_controllers  # noqa: F401
import src.application.usecases.approval.assign_approvers_usecase  # noqa: F401
import src.application.usecases.external_link.create_external_link_usecase  # noqa: F401
import src.application.usecases.external_link.decide_external_link_usecase  # noqa: F401
import src.application.usecases.external_link.revoke_external_link_usecase  # noqa: F401
import src.main.functions.approval.history  # noqa: F401
import src.main.functions.approval.list_approvers  # noqa: F401
import src.main.functions.external_link.view  # noqa: F401
from src.application.controllers.approval.assign_approvers_controller import (
    AssignApproversController,
)
from src.application.controllers.approval.get_approval_history_controller import (
    GetApprovalHistoryController,
)
from src.application.controllers.approval.list_approvers_controller import (
    ListApproversController,
)
from src.application.controllers.external_link.mutation_controllers import (
    CreateExternalLinkController,
    DecideExternalLinkController,
    RevokeExternalLinkController,
)
from src.application.controllers.external_link.view_external_link_controller import (
    ViewExternalLinkController,
)
from src.main.adapters.lambda_router_adapter import Route, lambda_router_adapter

ROUTES = [
    Route("POST", "/schedules/{schedule_id}/approvers", AssignApproversController),
    Route("GET", "/schedules/{schedule_id}/approvers", ListApproversController),
    Route("GET", "/schedules/{schedule_id}/events", GetApprovalHistoryController),
    Route("POST", "/schedules/{schedule_id}/external-links", CreateExternalLinkController),
    Route("DELETE", "/schedules/{schedule_id}/external-links/{link_id}", RevokeExternalLinkController),
    Route("GET", "/external/approval/{token}", ViewExternalLinkController),
    Route("POST", "/external/approval/{token}/decide", DecideExternalLinkController),
]

handler = lambda_router_adapter(ROUTES)
