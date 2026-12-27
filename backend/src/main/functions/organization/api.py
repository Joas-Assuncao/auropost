"""api.py — Lambda única do domínio organization (§15.6, exceção de recursos CFN).

Routes:
  GET    /organizations/me
  GET    /organizations/{org_id}/members
  POST   /organizations/{org_id}/invites
  GET    /organizations/{org_id}/invites
  DELETE /organizations/{org_id}/invites/{invite_id}
  GET    /invites/{token}                (público)
  POST   /invites/{token}/accept
"""

from __future__ import annotations

# ── Registro side-effect dos @injectable (entrypoints existentes + novos) ──
import src.application.controllers.organization.accept_invite_controller  # noqa: F401
import src.application.controllers.organization.list_invites_controller  # noqa: F401
import src.application.controllers.organization.preview_invite_controller  # noqa: F401
import src.application.controllers.organization.revoke_invite_controller  # noqa: F401
import src.application.controllers.organization.send_invite_controller  # noqa: F401
import src.application.usecases.organization.accept_invite_usecase  # noqa: F401
import src.application.usecases.organization.list_invites_usecase  # noqa: F401
import src.application.usecases.organization.preview_invite_usecase  # noqa: F401
import src.application.usecases.organization.revoke_invite_usecase  # noqa: F401
import src.application.usecases.organization.send_invite_usecase  # noqa: F401
import src.infra.database.repositories.organization_invite_repository  # noqa: F401
import src.infra.database.uow.unit_of_work  # noqa: F401
import src.main.functions.organization.get_organization  # noqa: F401
import src.main.functions.organization.list_members  # noqa: F401
from src.application.controllers.organization.accept_invite_controller import (
    AcceptInviteController,
)
from src.application.controllers.organization.get_organization_controller import (
    GetOrganizationController,
)
from src.application.controllers.organization.list_invites_controller import (
    ListInvitesController,
)
from src.application.controllers.organization.list_members_controller import (
    ListMembersController,
)
from src.application.controllers.organization.preview_invite_controller import (
    PreviewInviteController,
)
from src.application.controllers.organization.revoke_invite_controller import (
    RevokeInviteController,
)
from src.application.controllers.organization.send_invite_controller import (
    SendInviteController,
)
from src.main.adapters.lambda_router_adapter import Route, lambda_router_adapter

ROUTES = [
    Route("GET", "/organizations/me", GetOrganizationController),
    Route("GET", "/organizations/{org_id}/members", ListMembersController),
    Route("POST", "/organizations/{org_id}/invites", SendInviteController),
    Route("GET", "/organizations/{org_id}/invites", ListInvitesController),
    Route("DELETE", "/organizations/{org_id}/invites/{invite_id}", RevokeInviteController),
    Route("GET", "/invites/{token}", PreviewInviteController),
    Route("POST", "/invites/{token}/accept", AcceptInviteController),
]

handler = lambda_router_adapter(ROUTES)
