"""view.py — entry point Lambda para GET /external/approval/{token}."""

from __future__ import annotations

import src.application.controllers.external_link.view_external_link_controller  # noqa: F401
import src.application.usecases.external_link.view_external_link_usecase  # noqa: F401
import src.infra.database.repositories.external_link_repository  # noqa: F401
import src.infra.database.uow.unit_of_work  # noqa: F401
import src.shared.config.app_config  # noqa: F401
from src.application.controllers.external_link.view_external_link_controller import (
    ViewExternalLinkController,
)
from src.infra.database.session import init_session_factory
from src.main.adapters.lambda_http_adapter import lambda_http_adapter
from src.shared.config.env import DATABASE_URL

init_session_factory(DATABASE_URL)

handler = lambda_http_adapter(ViewExternalLinkController)
