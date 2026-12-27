"""
login.py — entry point Lambda para POST /auth/login.

Login não toca o banco — apenas Cognito. Por isso evitamos importar
session.py / sqlalchemy / psycopg no cold-start.
"""

from __future__ import annotations

import src.application.controllers.auth.login_controller  # noqa: F401
import src.application.usecases.auth.login_usecase  # noqa: F401
import src.infra.gateways.auth_gateway  # noqa: F401

# ── Registro side-effect dos @injectable ─────────────────────────────
import src.shared.config.app_config  # noqa: F401

# ─────────────────────────────────────────────────────────────────────
from src.application.controllers.auth.login_controller import LoginController
from src.main.adapters.lambda_http_adapter import lambda_http_adapter

handler = lambda_http_adapter(LoginController)
