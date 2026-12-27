"""get_organization.py — entry point Lambda para GET /organizations/me."""

from __future__ import annotations

import src.application.controllers.organization.get_organization_controller  # noqa: F401
import src.application.usecases.organization.get_organization_usecase  # noqa: F401
import src.infra.database.repositories.organization_membership_repository  # noqa: F401
import src.shared.config.app_config  # noqa: F401
from src.application.controllers.organization.get_organization_controller import (
    GetOrganizationController,
)
from src.infra.database.session import init_session_factory
from src.main.adapters.lambda_http_adapter import lambda_http_adapter
from src.shared.config.env import DATABASE_URL

init_session_factory(DATABASE_URL)

handler = lambda_http_adapter(GetOrganizationController)
