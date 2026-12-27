"""RevokeExternalLinkUseCase — DELETE /schedules/{schedule_id}/external-links/{link_id}."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import UTC, datetime

from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.services.authorization import (
    assert_schedule_access,
    require_user_id,
)
from src.infra.database.repositories.external_link_repository import (
    ExternalLinkRepository,
)
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable


@dataclass
class RevokeExternalLinkInput:
    schedule_id: str
    link_id: str
    account_id: str


@injectable
class RevokeExternalLinkUseCase:
    def __init__(self, external_link_repository: ExternalLinkRepository, uow: UnitOfWork) -> None:
        self.repo = external_link_repository
        self.uow = uow

    def execute(self, input: RevokeExternalLinkInput) -> None:
        user_id = require_user_id(input.account_id)
        schedule_id = uuid.UUID(input.schedule_id)
        link_id = uuid.UUID(input.link_id)
        with self.uow as session:
            publication, _content, _workspace = assert_schedule_access(session, schedule_id, user_id)
            link = self.repo.find_by_id_for_publication(link_id, publication.id)
            if link is None:
                raise ResourceNotFound("link not found")
            link.revoked_at = datetime.now(UTC)
