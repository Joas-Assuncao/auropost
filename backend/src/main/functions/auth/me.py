"""
me.py — entry point Lambda para GET /auth/me (rota privada).

O API Gateway JWT authorizer valida o id_token e injeta claims em
event.requestContext.authorizer.jwt.claims antes de chamar este Lambda.
"""

from __future__ import annotations

import src.application.controllers.auth.me_controller  # noqa: F401
import src.application.usecases.auth.me_usecase  # noqa: F401
import src.infra.database.repositories.user_repository  # noqa: F401
import src.infra.database.uow.unit_of_work  # noqa: F401

# ── Registro side-effect dos @injectable ─────────────────────────────
import src.shared.config.app_config  # noqa: F401
from src.application.controllers.auth.me_controller import MeController

# ─────────────────────────────────────────────────────────────────────
from src.infra.database.session import init_session_factory
from src.main.adapters.lambda_http_adapter import lambda_http_adapter
from src.shared.config.env import DATABASE_URL

init_session_factory(DATABASE_URL)

handler = lambda_http_adapter(MeController)
