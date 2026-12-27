"""api.py — Lambda única do domínio media (âncora visual da marca).

Routes:
  POST   /media/anchor-upload-url
  POST   /media/anchor-confirm
  DELETE /media/anchor
"""

from __future__ import annotations

import src.application.controllers.media.media_controllers  # noqa: F401
import src.application.usecases.media.anchor_usecases  # noqa: F401
import src.infra.database.repositories.onboarding_repository  # noqa: F401
import src.infra.database.uow.unit_of_work  # noqa: F401
import src.shared.config.app_config  # noqa: F401
from src.application.controllers.media.media_controllers import (
    AnchorConfirmController,
    AnchorDeleteController,
    AnchorUploadUrlController,
)
from src.infra.database.session import init_session_factory
from src.main.adapters.lambda_router_adapter import Route, lambda_router_adapter
from src.shared.config.env import DATABASE_URL

init_session_factory(DATABASE_URL)

ROUTES = [
    Route("POST", "/media/anchor-upload-url", AnchorUploadUrlController),
    Route("POST", "/media/anchor-confirm", AnchorConfirmController),
    Route("DELETE", "/media/anchor", AnchorDeleteController),
]

handler = lambda_router_adapter(ROUTES)
