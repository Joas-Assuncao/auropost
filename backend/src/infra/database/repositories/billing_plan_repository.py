"""BillingPlanRepository — leitura de planos de assinatura."""

from __future__ import annotations

import uuid

from sqlalchemy.orm import Session

from src.application.contracts.repository import Repository
from src.infra.database.models.legacy.billing import Plan
from src.kernel.di.injectable import injectable


@injectable
class BillingPlanRepository(Repository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_all(self) -> list[Plan]:
        return self.session.query(Plan).all()

    def find_by_id(self, plan_id: uuid.UUID) -> Plan | None:
        return self.session.query(Plan).filter(Plan.id == plan_id).first()

    def find_by_lookup_key(self, lookup_key: str) -> Plan | None:
        is_yearly = lookup_key.endswith("_yearly")
        return (
            self.session.query(Plan)
            .filter(
                Plan.lookup_key_yearly == lookup_key
                if is_yearly
                else Plan.lookup_key_monthly == lookup_key
            )
            .first()
        )
