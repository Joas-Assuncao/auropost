"""api.py — Lambda única do domínio schedule (+ calendar).

Routes:
  GET    /workspaces/{workspace_id}/calendar
  POST   /workspaces/{workspace_id}/schedules
  GET    /workspaces/{workspace_id}/schedules
  GET    /schedules/{schedule_id}
  PATCH  /schedules/{schedule_id}
  POST   /schedules/{schedule_id}/approve
  POST   /schedules/{schedule_id}/reject
  DELETE /schedules/{schedule_id}
  POST   /schedules/{schedule_id}/reactivate
"""

from __future__ import annotations

import src.application.controllers.schedule.schedule_controllers  # noqa: F401
import src.application.usecases.schedule.create_schedule_usecase  # noqa: F401
import src.application.usecases.schedule.mutate_schedule_usecases  # noqa: F401
import src.application.usecases.schedule.read_schedule_usecases  # noqa: F401
import src.infra.database.repositories.schedule_repository  # noqa: F401
import src.main.functions.calendar.list  # noqa: F401
from src.application.controllers.calendar.list_calendar_controller import (
    ListCalendarController,
)
from src.application.controllers.schedule.schedule_controllers import (
    ApproveScheduleController,
    CancelScheduleController,
    CreateScheduleController,
    GetScheduleController,
    ListSchedulesController,
    ReactivateScheduleController,
    RejectScheduleController,
    UpdateScheduleController,
)
from src.main.adapters.lambda_router_adapter import Route, lambda_router_adapter

ROUTES = [
    Route("GET", "/workspaces/{workspace_id}/calendar", ListCalendarController),
    Route("POST", "/workspaces/{workspace_id}/schedules", CreateScheduleController),
    Route("GET", "/workspaces/{workspace_id}/schedules", ListSchedulesController),
    Route("GET", "/schedules/{schedule_id}", GetScheduleController),
    Route("PATCH", "/schedules/{schedule_id}", UpdateScheduleController),
    Route("POST", "/schedules/{schedule_id}/approve", ApproveScheduleController),
    Route("POST", "/schedules/{schedule_id}/reject", RejectScheduleController),
    Route("DELETE", "/schedules/{schedule_id}", CancelScheduleController),
    Route("POST", "/schedules/{schedule_id}/reactivate", ReactivateScheduleController),
]

handler = lambda_router_adapter(ROUTES)
