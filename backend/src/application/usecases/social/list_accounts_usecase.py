"""ListSocialAccountsUseCase — lista accounts conectadas em um workspace."""

from __future__ import annotations

import json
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
from src.infra.gateways.insights.factory import get_insights_provider
from src.kernel.di.injectable import injectable


def _has_scopes(granted_raw: str | None, required: list[str]) -> bool:
    if not granted_raw:
        return False
    try:
        granted = set(json.loads(granted_raw))
    except (json.JSONDecodeError, TypeError):
        return False
    return set(required).issubset(granted)


@dataclass
class ListSocialAccountsInput:
    workspace_id: str
    account_id: str


@injectable
class ListSocialAccountsUseCase:
    def __init__(
        self,
        social_account_repository: SocialAccountRepository,
        uow: UnitOfWork,
    ) -> None:
        self.repo = social_account_repository
        self.uow = uow

    def execute(self, input: ListSocialAccountsInput) -> list[dict]:
        user_id = require_user_id(input.account_id)
        ws_id = uuid.UUID(input.workspace_id)
        with self.uow as session:
            assert_workspace_access(session, ws_id, user_id)
            rows = self.repo.list_active(ws_id)
        result = []
        for row in rows:
            insights_provider = get_insights_provider(row.platform)
            has_insights = bool(insights_provider) and _has_scopes(
                row.scopes, insights_provider.required_scopes if insights_provider else []
            )
            result.append(
                {
                    "platform": row.platform,
                    "username": row.username,
                    "external_id": row.external_id,
                    "connected_at": row.connected_at.isoformat() if row.connected_at else None,
                    "token_expires_at": row.token_expires_at.isoformat() if row.token_expires_at else None,
                    "capabilities": {
                        "publish": True,
                        "insights": has_insights,
                    },
                    "reconnect_required": insights_provider is not None and not has_insights,
                }
            )
        return result
