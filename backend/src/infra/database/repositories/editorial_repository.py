"""EditorialRepository — EditorialPlan, EditorialPlanItem."""

from __future__ import annotations

import uuid

from sqlalchemy.orm import Session

from src.application.contracts.repository import Repository
from src.infra.database.models.legacy.editorial import EditorialPlan, EditorialPlanItem
from src.kernel.di.injectable import injectable


@injectable
class EditorialRepository(Repository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_active_plans(self, workspace_id: uuid.UUID) -> list[EditorialPlan]:
        return (
            self.session.query(EditorialPlan)
            .filter(
                EditorialPlan.workspace_id == workspace_id,
                EditorialPlan.status != "expired",
            )
            .order_by(EditorialPlan.created_at.desc())
            .all()
        )

    def find_unseen_ready_plan(self, workspace_id: uuid.UUID) -> EditorialPlan | None:
        return (
            self.session.query(EditorialPlan)
            .filter(
                EditorialPlan.workspace_id == workspace_id,
                EditorialPlan.status == "ready",
                EditorialPlan.seen_at.is_(None),
            )
            .order_by(EditorialPlan.created_at.desc())
            .first()
        )

    def find_plan(self, plan_id: uuid.UUID) -> EditorialPlan | None:
        return self.session.query(EditorialPlan).filter(EditorialPlan.id == plan_id).first()

    def list_items(self, plan_id: uuid.UUID) -> list[EditorialPlanItem]:
        return (
            self.session.query(EditorialPlanItem)
            .filter(EditorialPlanItem.plan_id == plan_id)
            .order_by(EditorialPlanItem.position)
            .all()
        )

    def find_item(self, item_id: uuid.UUID) -> EditorialPlanItem | None:
        return self.session.query(EditorialPlanItem).filter(EditorialPlanItem.id == item_id).first()
