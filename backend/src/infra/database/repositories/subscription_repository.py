"""SubscriptionRepository — leitura/escrita de Subscription."""

from __future__ import annotations

import uuid

from sqlalchemy.orm import Session

from src.application.contracts.repository import Repository
from src.infra.database.models.legacy.billing import Subscription
from src.kernel.di.injectable import injectable

_ACTIVE_STATUSES = ("trialing", "active", "past_due", "incomplete")
_TERMINAL_STATUSES = ("canceled", "incomplete_expired")


@injectable
class SubscriptionRepository(Repository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def find_non_terminal_for_org(self, organization_id: uuid.UUID) -> Subscription | None:
        return (
            self.session.query(Subscription)
            .filter(
                Subscription.organization_id == organization_id,
                Subscription.status.notin_(_TERMINAL_STATUSES),
            )
            .first()
        )

    def find_active_for_org(self, organization_id: uuid.UUID) -> Subscription | None:
        return (
            self.session.query(Subscription)
            .filter(
                Subscription.organization_id == organization_id,
                Subscription.status.in_(_ACTIVE_STATUSES),
            )
            .order_by(Subscription.created_at.desc())
            .first()
        )

    def find_latest_canceled_for_org(self, organization_id: uuid.UUID) -> Subscription | None:
        return (
            self.session.query(Subscription)
            .filter(
                Subscription.organization_id == organization_id,
                Subscription.status == "canceled",
            )
            .order_by(Subscription.created_at.desc())
            .first()
        )
