"""DisconnectAccountUseCase — DELETE /workspaces/{workspace_id}/integrations/{platform}."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from src.application.services.authorization import (
    assert_workspace_access,
    require_user_id,
)
from src.infra.database.repositories.social_account_repository import (
    SocialAccountRepository,
)
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable


@dataclass
class DisconnectAccountInput:
    workspace_id: str
    platform: str
    account_id: str


@injectable
class DisconnectAccountUseCase:
    def __init__(self, social_account_repository: SocialAccountRepository, uow: UnitOfWork) -> None:
        self.repo = social_account_repository
        self.uow = uow

    def execute(self, input: DisconnectAccountInput) -> bool:
        user_id = require_user_id(input.account_id)
        workspace_id = uuid.UUID(input.workspace_id)
        with self.uow as session:
            assert_workspace_access(session, workspace_id, user_id)
            return self.repo.soft_delete(workspace_id, input.platform)
