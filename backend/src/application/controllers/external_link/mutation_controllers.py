"""Controllers de magic link — create/revoke (privados) e decide (público)."""

from __future__ import annotations

from pydantic import BaseModel

from src.application.contracts.controller import Response, SyncController
from src.application.controllers.external_link.schemas.external_link_bodies import (
    CreateExternalLinkBody,
    DecideExternalLinkBody,
)
from src.application.usecases.external_link.create_external_link_usecase import (
    CreateExternalLinkInput,
    CreateExternalLinkUseCase,
)
from src.application.usecases.external_link.decide_external_link_usecase import (
    DecideExternalLinkInput,
    DecideExternalLinkUseCase,
)
from src.application.usecases.external_link.revoke_external_link_usecase import (
    RevokeExternalLinkInput,
    RevokeExternalLinkUseCase,
)
from src.kernel.di.injectable import injectable


class _ScheduleParams(BaseModel):
    schedule_id: str


class _RevokeParams(BaseModel):
    schedule_id: str
    link_id: str


class _TokenParams(BaseModel):
    token: str


@injectable
class CreateExternalLinkController(SyncController):
    requires_auth = True
    body_schema = CreateExternalLinkBody
    params_schema = _ScheduleParams

    def __init__(self, create_external_link_usecase: CreateExternalLinkUseCase) -> None:
        self.usecase = create_external_link_usecase

    def handle(self, body: CreateExternalLinkBody, params: _ScheduleParams, query, account_id, _cookies=None) -> Response:
        result = self.usecase.execute(
            CreateExternalLinkInput(
                schedule_id=params.schedule_id,
                account_id=account_id,
                expires_in_days=body.expires_in_days,
                client_email=str(body.client_email) if body.client_email else None,
                client_name=body.client_name,
            )
        )
        return Response(
            status_code=200,
            body={
                "id": str(result.id),
                "portal_url": result.portal_url,
                "expires_at": result.expires_at.isoformat(),
                "client_email": result.client_email,
                "client_name": result.client_name,
            },
        )


@injectable
class RevokeExternalLinkController(SyncController):
    requires_auth = True
    params_schema = _RevokeParams

    def __init__(self, revoke_external_link_usecase: RevokeExternalLinkUseCase) -> None:
        self.usecase = revoke_external_link_usecase

    def handle(self, body, params: _RevokeParams, query, account_id, _cookies=None) -> Response:
        self.usecase.execute(
            RevokeExternalLinkInput(schedule_id=params.schedule_id, link_id=params.link_id, account_id=account_id)
        )
        return Response(status_code=200, body={"revoked": True})


@injectable
class DecideExternalLinkController(SyncController):
    requires_auth = False
    body_schema = DecideExternalLinkBody
    params_schema = _TokenParams

    def __init__(self, decide_external_link_usecase: DecideExternalLinkUseCase) -> None:
        self.usecase = decide_external_link_usecase

    def handle(self, body: DecideExternalLinkBody, params: _TokenParams, query, account_id, _cookies=None) -> Response:
        result = self.usecase.execute(
            DecideExternalLinkInput(
                token=params.token,
                decision=body.decision,
                name=body.name,
                email=str(body.email),
                note=body.note,
            )
        )
        return Response(status_code=200, body={"status": result.status, "decision": result.decision})
