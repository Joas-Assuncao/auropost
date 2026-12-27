"""Controllers do domínio editorial (planejamento mensal de conteúdo)."""

from __future__ import annotations

from src.application.contracts.controller import Response, SyncController
from src.application.controllers.editorial.schemas import (
    ItemParams,
    PlanParams,
    RejectItemBody,
    ReplanBody,
    WorkspaceParams,
)
from src.application.usecases.editorial.item_usecases import (
    ApproveItemInput,
    ApproveItemUseCase,
    RejectItemInput,
    RejectItemUseCase,
)
from src.application.usecases.editorial.list_and_detail_usecases import (
    GetPlanInput,
    GetPlanUseCase,
    ListPlansInput,
    ListPlansUseCase,
    MarkSeenInput,
    MarkSeenUseCase,
    UnseenPlanInput,
    UnseenPlanUseCase,
)
from src.application.usecases.editorial.replan_usecase import (
    ReplanWithFeedbackInput,
    ReplanWithFeedbackUseCase,
)
from src.kernel.di.injectable import injectable


class _EditorialController(SyncController):
    requires_auth = True


@injectable
class ListPlansController(_EditorialController):
    params_schema = WorkspaceParams

    def __init__(self, list_plans_usecase: ListPlansUseCase) -> None:
        self.usecase = list_plans_usecase

    def handle(self, body, params: WorkspaceParams, query, account_id, _cookies=None) -> Response:
        data = self.usecase.execute(ListPlansInput(workspace_id=params.workspace_id, account_id=account_id))
        return Response(status_code=200, body=data)


@injectable
class UnseenPlanController(_EditorialController):
    params_schema = WorkspaceParams

    def __init__(self, unseen_plan_usecase: UnseenPlanUseCase) -> None:
        self.usecase = unseen_plan_usecase

    def handle(self, body, params: WorkspaceParams, query, account_id, _cookies=None) -> Response:
        data = self.usecase.execute(UnseenPlanInput(workspace_id=params.workspace_id, account_id=account_id))
        return Response(status_code=200, body=data)


@injectable
class GetPlanController(_EditorialController):
    params_schema = PlanParams

    def __init__(self, get_plan_usecase: GetPlanUseCase) -> None:
        self.usecase = get_plan_usecase

    def handle(self, body, params: PlanParams, query, account_id, _cookies=None) -> Response:
        data = self.usecase.execute(GetPlanInput(plan_id=params.plan_id, account_id=account_id))
        return Response(status_code=200, body=data)


@injectable
class MarkSeenController(_EditorialController):
    params_schema = PlanParams

    def __init__(self, mark_seen_usecase: MarkSeenUseCase) -> None:
        self.usecase = mark_seen_usecase

    def handle(self, body, params: PlanParams, query, account_id, _cookies=None) -> Response:
        data = self.usecase.execute(MarkSeenInput(plan_id=params.plan_id, account_id=account_id))
        return Response(status_code=200, body=data)


@injectable
class ApproveItemController(_EditorialController):
    params_schema = ItemParams

    def __init__(self, approve_item_usecase: ApproveItemUseCase) -> None:
        self.usecase = approve_item_usecase

    def handle(self, body, params: ItemParams, query, account_id, _cookies=None) -> Response:
        data = self.usecase.execute(ApproveItemInput(item_id=params.item_id, account_id=account_id))
        return Response(status_code=200, body=data)


@injectable
class RejectItemController(_EditorialController):
    params_schema = ItemParams
    body_schema = RejectItemBody

    def __init__(self, reject_item_usecase: RejectItemUseCase) -> None:
        self.usecase = reject_item_usecase

    def handle(self, body: RejectItemBody, params: ItemParams, query, account_id, _cookies=None) -> Response:
        data = self.usecase.execute(
            RejectItemInput(
                item_id=params.item_id,
                account_id=account_id,
                rejected_parts=body.rejected_parts,
                revision_note=body.revision_note,
            )
        )
        return Response(status_code=200, body=data)


@injectable
class ReplanPlanController(_EditorialController):
    params_schema = PlanParams
    body_schema = ReplanBody

    def __init__(self, replan_with_feedback_usecase: ReplanWithFeedbackUseCase) -> None:
        self.usecase = replan_with_feedback_usecase

    def handle(self, body: ReplanBody, params: PlanParams, query, account_id, _cookies=None) -> Response:
        data = self.usecase.execute(
            ReplanWithFeedbackInput(plan_id=params.plan_id, account_id=account_id, feedback=body.feedback)
        )
        return Response(status_code=200, body=data)
