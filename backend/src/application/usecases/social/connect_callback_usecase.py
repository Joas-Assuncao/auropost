"""ConnectCallbackUseCase — GET /integrations/oauth/{platform}/callback (troca do code + persistência)."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from src.application.errors.http.bad_request import BadRequest
from src.infra.database.repositories.social_account_repository import (
    SocialAccountRepository,
)
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.infra.gateways.jobs.base import WorkerKey
from src.infra.gateways.social.config import resolve_api_base_url
from src.infra.gateways.social.oauth_state import OAuthStateError, verify_state
from src.infra.gateways.social.providers.registry import get_provider
from src.kernel.di.injectable import injectable


@dataclass
class ConnectCallbackInput:
    platform: str
    code: str
    state: str


@dataclass
class ConnectCallbackResult:
    workspace_id: uuid.UUID
    origin: str | None
    return_path: str | None


@injectable
class ConnectCallbackUseCase:
    def __init__(self, social_account_repository: SocialAccountRepository, uow: UnitOfWork) -> None:
        self.repo = social_account_repository
        self.uow = uow

    async def execute(self, input: ConnectCallbackInput) -> ConnectCallbackResult:
        try:
            payload = verify_state(input.state)
        except OAuthStateError as exc:
            raise BadRequest(str(exc)) from exc
        if payload.platform != input.platform:
            raise BadRequest("state/platform mismatch")

        provider = get_provider(input.platform)
        base_url = resolve_api_base_url()
        raw_tokens = await provider.exchange_code(input.code, code_verifier=payload.code_verifier, base_url=base_url)
        account, final_tokens = await provider.fetch_account(raw_tokens)

        with self.uow:
            social_account = self.repo.upsert(payload.workspace_id, input.platform, account, final_tokens)

        from src.infra.gateways.jobs.factory import (
            get_worker_dispatcher,  # noqa: PLC0415
        )

        dispatcher = get_worker_dispatcher()
        dispatcher.dispatch(WorkerKey.editorial_plan, {"workspace_id": str(payload.workspace_id)})
        if input.platform == "instagram":
            dispatcher.dispatch(
                WorkerKey.external_posts_sync,
                {"social_account_id": str(social_account.id), "force_refresh_metrics": False},
            )
        return ConnectCallbackResult(
            workspace_id=payload.workspace_id, origin=payload.origin, return_path=payload.return_path
        )
