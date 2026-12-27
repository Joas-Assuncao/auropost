"""ListPlansUseCase — lista planos com preços e limites do payment provider."""

from __future__ import annotations

import logging

from src.infra.database.repositories.billing_plan_repository import (
    BillingPlanRepository,
)
from src.kernel.di.injectable import injectable

logger = logging.getLogger(__name__)

_LIMIT_ZERO = {
    "posts_per_month": 0,
    "emails_per_month": 0,
    "blog_articles_per_month": 0,
    "max_workspaces": 0,
    "max_team_members": 0,
    "competitors": 0,
}


def _resolve_price_amount(provider, lookup_key: str | None, fallback: float | None) -> float:
    if not lookup_key:
        return fallback or 0.0
    try:
        return provider.get_price_amount(lookup_key)
    except ValueError:
        logger.warning("Could not resolve price for lookup_key='%s', using cached value", lookup_key)
        return fallback or 0.0


@injectable
class ListPlansUseCase:
    def __init__(self, billing_plan_repository: BillingPlanRepository) -> None:
        self.billing_plan_repository = billing_plan_repository

    def execute(self) -> list[dict]:
        from src.infra.gateways.payments.factory import get_payment_provider
        provider = get_payment_provider()

        plans = self.billing_plan_repository.list_all()
        result: list[dict] = []
        for plan in plans:
            lookup_key = plan.lookup_key_monthly or plan.lookup_key_yearly
            limits = provider.get_plan_limits(lookup_key) if lookup_key else _LIMIT_ZERO
            price_monthly = _resolve_price_amount(provider, plan.lookup_key_monthly, plan.price_monthly)
            price_yearly = _resolve_price_amount(provider, plan.lookup_key_yearly, plan.price_yearly)
            result.append({
                "id": str(plan.id),
                "name": plan.name,
                "price_monthly": price_monthly,
                "price_yearly": price_yearly,
                "lookup_key_monthly": plan.lookup_key_monthly,
                "lookup_key_yearly": plan.lookup_key_yearly,
                "limits": limits,
            })

        result.sort(key=lambda p: p["price_monthly"])
        return result
