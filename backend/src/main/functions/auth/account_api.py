"""account_api.py — Lambda de auth COM banco (layer BaseDb).

Routes:
  POST /auth/register
  GET  /auth/me
  GET  /auth/google/callback
"""

from __future__ import annotations

import src.application.controllers.auth.google_callback_controller  # noqa: F401
import src.application.usecases.auth.google_callback_usecase  # noqa: F401
import src.infra.database.repositories.organization_repository  # noqa: F401
import src.infra.database.uow.unit_of_work  # noqa: F401
import src.main.functions.auth.me  # noqa: F401
import src.main.functions.auth.register  # noqa: F401
from src.application.controllers.auth.google_callback_controller import (
    GoogleCallbackController,
)
from src.application.controllers.auth.me_controller import MeController
from src.application.controllers.auth.register_controller import RegisterController
from src.main.adapters.lambda_router_adapter import Route, lambda_router_adapter

ROUTES = [
    Route("POST", "/auth/register", RegisterController),
    Route("GET", "/auth/me", MeController),
    Route("GET", "/auth/google/callback", GoogleCallbackController),
]

handler = lambda_router_adapter(ROUTES)
