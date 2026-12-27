"""list.py — entry point Lambda para GET /workspaces."""

from __future__ import annotations

import src.application.controllers.workspace.list_controller  # noqa: F401
import src.application.usecases.workspace.list_usecase  # noqa: F401
import src.infra.database.repositories.user_repository  # noqa: F401
import src.infra.database.repositories.workspace_repository  # noqa: F401
import src.shared.config.app_config  # noqa: F401
from src.application.controllers.workspace.list_controller import (
    ListWorkspacesController,
)
from src.infra.database.session import init_session_factory
from src.main.adapters.lambda_http_adapter import lambda_http_adapter
from src.shared.config.env import DATABASE_URL

init_session_factory(DATABASE_URL)

handler = lambda_http_adapter(ListWorkspacesController)
