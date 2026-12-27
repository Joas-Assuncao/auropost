"""api.py — Lambda única do domínio social (integrações OAuth).

Routes:
  GET    /workspaces/{workspace_id}/integrations
  GET    /workspaces/{workspace_id}/integrations/{platform}/connect
  GET    /integrations/oauth/{platform}/callback   (público)
  DELETE /workspaces/{workspace_id}/integrations/{platform}
"""

from __future__ import annotations

import src.application.controllers.social.connection_controllers  # noqa: F401
import src.application.usecases.social.build_connect_url_usecase  # noqa: F401
import src.application.usecases.social.connect_callback_usecase  # noqa: F401
import src.application.usecases.social.disconnect_account_usecase  # noqa: F401
import src.infra.database.uow.unit_of_work  # noqa: F401
import src.main.functions.social.list_accounts  # noqa: F401
from src.application.controllers.social.connection_controllers import (
    SocialAccountDisconnectController,
    SocialConnectCallbackController,
    SocialConnectStartController,
)
from src.application.controllers.social.list_accounts_controller import (
    ListSocialAccountsController,
)
from src.main.adapters.lambda_router_adapter import Route, lambda_router_adapter

ROUTES = [
    Route("GET", "/workspaces/{workspace_id}/integrations", ListSocialAccountsController),
    Route("GET", "/workspaces/{workspace_id}/integrations/{platform}/connect", SocialConnectStartController),
    Route("GET", "/integrations/oauth/{platform}/callback", SocialConnectCallbackController),
    Route("DELETE", "/workspaces/{workspace_id}/integrations/{platform}", SocialAccountDisconnectController),
]

handler = lambda_router_adapter(ROUTES)
