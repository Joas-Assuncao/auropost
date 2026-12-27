"""GetOrganizationController — GET /organizations/me (privado)."""

from __future__ import annotations

from src.application.contracts.controller import Response, SyncController
from src.application.usecases.organization.get_organization_usecase import (
    GetOrganizationInput,
    GetOrganizationUseCase,
)
from src.kernel.di.injectable import injectable


@injectable
class GetOrganizationController(SyncController):
    requires_auth = True

    def __init__(self, get_organization_usecase: GetOrganizationUseCase) -> None:
        self.get_organization_usecase = get_organization_usecase

    def handle(self, body, params, query, account_id, _cookies=None) -> Response:
        data = self.get_organization_usecase.execute(GetOrganizationInput(account_id=account_id))
        return Response(status_code=200, body=data)
