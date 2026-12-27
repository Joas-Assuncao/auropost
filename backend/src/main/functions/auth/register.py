"""
register.py — entry point Lambda para POST /auth/register.
"""

from __future__ import annotations

import src.application.controllers.auth.register_controller  # noqa: F401
import src.application.usecases.auth.register_usecase  # noqa: F401
import src.infra.database.repositories.organization_repository  # noqa: F401
import src.infra.database.repositories.user_repository  # noqa: F401
import src.infra.database.uow.unit_of_work  # noqa: F401
import src.infra.gateways.auth_gateway  # noqa: F401

# ── Registro side-effect dos @injectable ─────────────────────────────
import src.shared.config.app_config  # noqa: F401
from src.application.controllers.auth.register_controller import RegisterController

# ─────────────────────────────────────────────────────────────────────
from src.infra.database.session import init_session_factory
from src.main.adapters.lambda_http_adapter import lambda_http_adapter
from src.shared.config.env import DATABASE_URL

init_session_factory(DATABASE_URL)

handler = lambda_http_adapter(RegisterController)
