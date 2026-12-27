"""get.py — entry point Lambda para GET /ideas/{idea_id}."""

from __future__ import annotations

import src.application.controllers.idea.get_idea_controller  # noqa: F401
import src.application.usecases.idea.get_idea_usecase  # noqa: F401
import src.infra.database.repositories.idea_repository  # noqa: F401
import src.infra.database.uow.unit_of_work  # noqa: F401
import src.shared.config.app_config  # noqa: F401
from src.application.controllers.idea.get_idea_controller import GetIdeaController
from src.infra.database.session import init_session_factory
from src.main.adapters.lambda_http_adapter import lambda_http_adapter
from src.shared.config.env import DATABASE_URL

init_session_factory(DATABASE_URL)

handler = lambda_http_adapter(GetIdeaController)
