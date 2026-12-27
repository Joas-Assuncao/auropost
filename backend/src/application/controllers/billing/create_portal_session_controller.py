"""CreatePortalSessionController — POST /billing/portal-session (privado)."""

from __future__ import annotations

from src.application.contracts.controller import Response, SyncController
from src.application.controllers.billing.schemas.portal_session_body import (
    PortalSessionBody,
)
from src.application.services.authorization import require_user_id
from src.application.usecases.billing.create_portal_session_usecase import (
    CreatePortalSessionUseCase,
)
from src.kernel.di.injectable import injectable


@injectable
class CreatePortalSessionController(SyncController):
    requires_auth = True
    body_schema = PortalSessionBody

    def __init__(self, create_portal_session_usecase: CreatePortalSessionUseCase) -> None:
        self.create_portal_session_usecase = create_portal_session_usecase

    def handle(self, body: PortalSessionBody, params, query, account_id, cookies=None) -> Response:
        user_id = require_user_id(account_id)
        portal_url = self.create_portal_session_usecase.execute(user_id, body.return_url)
        return Response(status_code=200, body={"portal_url": portal_url})
