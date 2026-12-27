"""api.py — Lambda única do domínio workspace (+ performance).

Routes:
  GET   /workspaces
  POST  /workspaces
  GET   /workspaces/{workspaceId}
  PATCH /workspaces/{workspaceId}
  GET   /workspaces/{workspace_id}/performance
"""

from __future__ import annotations

import src.application.controllers.workspace.create_workspace_controller  # noqa: F401
import src.application.controllers.workspace.update_workspace_controller  # noqa: F401
import src.application.usecases.workspace.create_workspace_usecase  # noqa: F401
import src.application.usecases.workspace.update_workspace_usecase  # noqa: F401
import src.infra.database.uow.unit_of_work  # noqa: F401
import src.main.functions.performance.overview  # noqa: F401
import src.main.functions.workspace.get  # noqa: F401
import src.main.functions.workspace.list  # noqa: F401
from src.application.controllers.performance.get_overview_controller import (
    GetPerformanceOverviewController,
)
from src.application.controllers.workspace.create_workspace_controller import (
    CreateWorkspaceController,
)
from src.application.controllers.workspace.get_workspace_controller import (
    GetWorkspaceController,
)
from src.application.controllers.workspace.list_controller import (
    ListWorkspacesController,
)
from src.application.controllers.workspace.update_workspace_controller import (
    UpdateWorkspaceController,
)
from src.main.adapters.lambda_router_adapter import Route, lambda_router_adapter

ROUTES = [
    Route("GET", "/workspaces", ListWorkspacesController),
    Route("POST", "/workspaces", CreateWorkspaceController),
    Route("GET", "/workspaces/{workspaceId}", GetWorkspaceController),
    Route("PATCH", "/workspaces/{workspaceId}", UpdateWorkspaceController),
    Route("GET", "/workspaces/{workspace_id}/performance", GetPerformanceOverviewController),
]

handler = lambda_router_adapter(ROUTES)
