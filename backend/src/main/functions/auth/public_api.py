"""public_api.py — Lambda de auth SEM banco (layer BaseNoDb).

Routes:
  POST /auth/login
  GET  /auth/google
  POST /auth/logout
  POST /auth/refresh

Não importar nada que puxe sqlalchemy/psycopg: preserva o cold start do login.
"""

from __future__ import annotations

import src.application.controllers.auth.google_auth_controller  # noqa: F401
import src.application.controllers.auth.logout_controller  # noqa: F401
import src.application.controllers.auth.refresh_controller  # noqa: F401
import src.application.usecases.auth.google_auth_url_usecase  # noqa: F401
import src.application.usecases.auth.refresh_session_usecase  # noqa: F401
import src.main.functions.auth.login  # noqa: F401
from src.application.controllers.auth.google_auth_controller import GoogleAuthController
from src.application.controllers.auth.login_controller import LoginController
from src.application.controllers.auth.logout_controller import LogoutController
from src.application.controllers.auth.refresh_controller import RefreshController
from src.main.adapters.lambda_router_adapter import Route, lambda_router_adapter

ROUTES = [
    Route("POST", "/auth/login", LoginController),
    Route("GET", "/auth/google", GoogleAuthController),
    Route("POST", "/auth/logout", LogoutController),
    Route("POST", "/auth/refresh", RefreshController),
]

handler = lambda_router_adapter(ROUTES)
