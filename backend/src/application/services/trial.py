"""Criação do trial automático (sem cartão) de uma organização.

Extraído de CompleteOnboardingUseCase para ser reusado pelo backfill
(`scripts/backfill_auto_trial.py`), que precisa criar o mesmo trial para orgs
que concluíram o onboarding enquanto o SDK do Stripe faltava na lambda.
"""

from __future__ import annotations

import logging
import uuid
from datetime import datetime

from sqlalchemy.orm import Session

from src.application.services.quota import (
    TRIAL_DAYS,
    TRIAL_DEFAULT_PLAN_LOOKUP_KEY,
)
from src.infra.database.models.legacy.billing import Subscription
from src.infra.database.repositories.billing_plan_repository import (
    BillingPlanRepository,
)
from src.infra.database.repositories.subscription_repository import (
    SubscriptionRepository,
)

logger = logging.getLogger(__name__)


def start_auto_trial(
    session: Session,
    subscription_repository: SubscriptionRepository,
    billing_plan_repository: BillingPlanRepository,
    organization_id: uuid.UUID,
    email: str | None,
) -> datetime | None:
    """Cria uma Subscription trialing sem payment method para a org, se ela ainda
    não tiver nenhuma assinatura não-terminal. Best-effort: falhas aqui não devem
    impedir a conclusão do onboarding."""
    if subscription_repository.find_non_terminal_for_org(organization_id):
        return None
    if not email:
        logger.warning("auto trial skipped: actor has no email, org=%s", organization_id)
        return None

    plan = billing_plan_repository.find_by_lookup_key(TRIAL_DEFAULT_PLAN_LOOKUP_KEY)
    if not plan:
        logger.error(
            "auto trial skipped: default plan lookup_key='%s' not found, org=%s",
            TRIAL_DEFAULT_PLAN_LOOKUP_KEY,
            organization_id,
        )
        return None

    try:
        from src.infra.gateways.payments.factory import (
            get_payment_provider,  # noqa: PLC0415
        )

        provider = get_payment_provider()
        customer_id = provider.create_customer(
            email=email, metadata={"organization_id": str(organization_id)}
        )
        trial = provider.create_trial_subscription(
            customer_id=customer_id,
            lookup_key=TRIAL_DEFAULT_PLAN_LOOKUP_KEY,
            trial_days=TRIAL_DAYS,
            metadata={"organization_id": str(organization_id), "plan_id": str(plan.id)},
        )
    except Exception:
        logger.exception("auto trial: failed to create Stripe trial subscription, org=%s", organization_id)
        return None

    sub = Subscription(
        organization_id=organization_id,
        plan_id=plan.id,
        payment_provider="stripe",
        external_customer_id=customer_id,
        external_subscription_id=trial.external_subscription_id,
        status=trial.status,
        current_period_start=trial.current_period_start,
        current_period_end=trial.current_period_end,
        trial_end=trial.trial_end,
    )
    session.add(sub)
    return trial.trial_end
