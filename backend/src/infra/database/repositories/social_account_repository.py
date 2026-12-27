"""SocialAccountRepository — contas sociais conectadas a um workspace."""

from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy import and_, select
from sqlalchemy.orm import Session

from src.application.contracts.repository import Repository
from src.infra.database.models.legacy.social import SocialAccount
from src.infra.gateways.crypto.token_cipher import encrypt
from src.infra.gateways.social.providers.base import ProviderAccount, ProviderTokens
from src.kernel.di.injectable import injectable


@injectable
class SocialAccountRepository(Repository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def _active_for_platform(self, workspace_id: uuid.UUID, platform: str) -> list[SocialAccount]:
        stmt = select(SocialAccount).where(
            and_(
                SocialAccount.workspace_id == workspace_id,
                SocialAccount.platform == platform,
                SocialAccount.deleted_at.is_(None),
            )
        )
        return list(self.session.execute(stmt).scalars().all())

    def list_active(self, workspace_id: uuid.UUID) -> list[SocialAccount]:
        stmt = select(SocialAccount).where(
            and_(
                SocialAccount.workspace_id == workspace_id,
                SocialAccount.deleted_at.is_(None),
            )
        )
        return list(self.session.execute(stmt).scalars().all())

    def upsert(
        self,
        workspace_id: uuid.UUID,
        platform: str,
        account: ProviderAccount,
        tokens: ProviderTokens,
    ) -> SocialAccount:
        """Soft-deleta conexões ativas da plataforma e grava uma nova linha (tokens cifrados)."""
        now = datetime.now(UTC)
        for old in self._active_for_platform(workspace_id, platform):
            old.deleted_at = now

        expires_at = now + timedelta(seconds=int(tokens.expires_in)) if tokens.expires_in else None
        row = SocialAccount(
            workspace_id=workspace_id,
            platform=platform,
            username=account.username,
            external_id=account.external_id,
            access_token=encrypt(tokens.access_token),
            refresh_token=encrypt(tokens.refresh_token) if tokens.refresh_token else None,
            token_expires_at=expires_at,
            scopes=json.dumps(tokens.scopes) if tokens.scopes else None,
            connected_at=now,
        )
        self.session.add(row)
        self.session.flush()
        return row

    def soft_delete(self, workspace_id: uuid.UUID, platform: str) -> bool:
        rows = self._active_for_platform(workspace_id, platform)
        if not rows:
            return False
        now = datetime.now(UTC)
        for row in rows:
            row.deleted_at = now
        return True
