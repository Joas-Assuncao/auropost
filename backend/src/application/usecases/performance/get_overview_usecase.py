"""GetPerformanceOverviewUseCase — aggregated post metrics for a workspace."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from src.application.services.authorization import (
    assert_workspace_access,
    require_user_id,
)
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.infra.gateways.insights.aggregator import (
    build_performance_digest,
    list_top_posts,
)
from src.kernel.di.injectable import injectable

_LOOKBACK_DAYS = 30


@dataclass
class GetPerformanceOverviewInput:
    workspace_id: str
    account_id: str


@injectable
class GetPerformanceOverviewUseCase:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow

    def execute(self, input: GetPerformanceOverviewInput) -> dict:
        user_id = require_user_id(input.account_id)
        ws_id = uuid.UUID(input.workspace_id)

        with self.uow as session:
            assert_workspace_access(session, ws_id, user_id)
            digest = build_performance_digest(session, ws_id, lookback_days=_LOOKBACK_DAYS)
            top_posts = list_top_posts(session, ws_id, lookback_days=_LOOKBACK_DAYS, limit=5)

        if digest is None:
            return {
                "has_data": False,
                "sample_size": len(top_posts),
                "top_posts": top_posts,
            }

        best_format = max(digest.by_visual_format.items(), key=lambda kv: kv[1]["avg_er"], default=(None, None))

        return {
            "has_data": True,
            "sample_size": digest.sample_size,
            "avg_engagement_rate": digest.avg_engagement_rate,
            "avg_reach": digest.avg_reach,
            "best_format": best_format[0],
            "top_posts": top_posts,
            "by_visual_format": digest.by_visual_format,
        }
