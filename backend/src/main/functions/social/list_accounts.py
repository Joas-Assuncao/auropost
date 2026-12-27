"""list_accounts.py — entry point Lambda para GET /workspaces/{workspace_id}/integrations."""

from __future__ import annotations

import src.application.controllers.social.list_accounts_controller  # noqa: F401
import src.application.usecases.social.list_accounts_usecase  # noqa: F401
import src.infra.database.repositories.social_account_repository  # noqa: F401
import src.infra.database.uow.unit_of_work  # noqa: F401
import src.shared.config.app_config  # noqa: F401
from src.application.controllers.social.list_accounts_controller import (
    ListSocialAccountsController,
)
from src.infra.database.session import init_session_factory
from src.main.adapters.lambda_http_adapter import lambda_http_adapter
from src.shared.config.env import DATABASE_URL

init_session_factory(DATABASE_URL)

handler = lambda_http_adapter(ListSocialAccountsController)
