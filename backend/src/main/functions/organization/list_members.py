"""list_members.py — entry point Lambda para GET /organizations/{org_id}/members."""

from __future__ import annotations

import src.application.controllers.organization.list_members_controller  # noqa: F401
import src.application.usecases.organization.list_members_usecase  # noqa: F401
import src.infra.database.repositories.organization_membership_repository  # noqa: F401
import src.infra.database.uow.unit_of_work  # noqa: F401
import src.shared.config.app_config  # noqa: F401
from src.application.controllers.organization.list_members_controller import (
    ListMembersController,
)
from src.infra.database.session import init_session_factory
from src.main.adapters.lambda_http_adapter import lambda_http_adapter
from src.shared.config.env import DATABASE_URL

init_session_factory(DATABASE_URL)

handler = lambda_http_adapter(ListMembersController)
