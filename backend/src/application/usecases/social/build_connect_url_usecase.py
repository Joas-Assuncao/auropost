"""BuildConnectUrlUseCase — GET /workspaces/{workspace_id}/integrations/{platform}/connect."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from src.application.services.authorization import (
    assert_workspace_access,
    require_user_id,
)
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.infra.gateways.social.config import resolve_api_base_url
from src.infra.gateways.social.oauth_state import issue_state
from src.infra.gateways.social.providers.registry import get_provider
from src.infra.gateways.social.providers.twitter import generate_pkce_pair
from src.kernel.di.injectable import injectable


@dataclass
class BuildConnectUrlInput:
    workspace_id: str
    platform: str
    account_id: str
    origin: str | None = None
    return_path: str | None = None


@injectable
class BuildConnectUrlUseCase:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow

    def execute(self, input: BuildConnectUrlInput) -> str:
        user_id = require_user_id(input.account_id)
        workspace_id = uuid.UUID(input.workspace_id)
        provider = get_provider(input.platform)
        with self.uow as session:
            assert_workspace_access(session, workspace_id, user_id)

        code_verifier = code_challenge = None
        if input.platform == "twitter":
            code_verifier, code_challenge = generate_pkce_pair()

        state = issue_state(
            workspace_id,
            input.platform,
            code_verifier=code_verifier,
            origin=input.origin,
            return_path=input.return_path,
        )
        return provider.build_auth_url(state, code_challenge=code_challenge, base_url=resolve_api_base_url())
