"""api.py — Lambda única do domínio user (LGPD).

Routes:
  GET    /user/data-export
  DELETE /user/data
"""

from __future__ import annotations

import src.application.controllers.user.delete_user_data_controller  # noqa: F401
import src.application.controllers.user.export_user_data_controller  # noqa: F401
import src.application.usecases.user.delete_user_data_usecase  # noqa: F401
import src.application.usecases.user.export_user_data_usecase  # noqa: F401
import src.infra.database.repositories.user_data_repository  # noqa: F401
import src.infra.database.repositories.workspace_repository  # noqa: F401
import src.infra.database.uow.unit_of_work  # noqa: F401
import src.shared.config.app_config  # noqa: F401
from src.application.controllers.user.delete_user_data_controller import (
    DeleteUserDataController,
)
from src.application.controllers.user.export_user_data_controller import (
    ExportUserDataController,
)
from src.infra.database.session import init_session_factory
from src.main.adapters.lambda_router_adapter import Route, lambda_router_adapter
from src.shared.config.env import DATABASE_URL

init_session_factory(DATABASE_URL)

ROUTES = [
    Route("GET", "/user/data-export", ExportUserDataController),
    Route("DELETE", "/user/data", DeleteUserDataController),
]

handler = lambda_router_adapter(ROUTES)
