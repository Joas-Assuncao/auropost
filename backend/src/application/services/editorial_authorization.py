"""Authorization helpers para o domínio editorial (plano mensal de conteúdo)."""

from __future__ import annotations

import uuid

from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.services.authorization import assert_workspace_access
from src.infra.database.models.legacy.editorial import EditorialPlan, EditorialPlanItem
from src.infra.database.models.legacy.organization import Workspace
from src.infra.database.repositories.editorial_repository import EditorialRepository


def assert_plan_access(
    repo: EditorialRepository, plan_id: uuid.UUID, user_id: uuid.UUID
) -> tuple[EditorialPlan, Workspace]:
    plan = repo.find_plan(plan_id)
    if plan is None:
        raise ResourceNotFound("editorial plan not found")
    workspace = assert_workspace_access(repo.session, plan.workspace_id, user_id)
    return plan, workspace


def assert_item_access(
    repo: EditorialRepository, item_id: uuid.UUID, user_id: uuid.UUID
) -> tuple[EditorialPlanItem, EditorialPlan, Workspace]:
    item = repo.find_item(item_id)
    if item is None:
        raise ResourceNotFound("editorial plan item not found")
    plan, workspace = assert_plan_access(repo, item.plan_id, user_id)
    return item, plan, workspace
