"""Backfill plans.name/price_monthly/price_yearly from Stripe (one-shot).

Run once after enabling the webhook handlers to align existing rows, or after
editing prices/products directly in the Stripe dashboard.
Usage: python -m scripts.sync_plans_from_stripe
"""
from __future__ import annotations

from decimal import Decimal

from dotenv import load_dotenv

load_dotenv()

from src.infra.database.models.legacy.billing import Plan  # noqa: E402
from src.infra.database.session import init_session_factory, session_scope  # noqa: E402
from src.infra.gateways.payments.factory import get_payment_provider  # noqa: E402
from src.shared.config.env import DATABASE_URL  # noqa: E402

_EXPECTED_YEARLY_MULTIPLIER = 10


def main() -> None:
    init_session_factory(DATABASE_URL)
    provider = get_payment_provider()

    with session_scope() as session:
        for plan in session.query(Plan).all():
            if not plan.lookup_key_monthly and not plan.lookup_key_yearly:
                print(f"skip {plan.name}: no lookup_key")
                continue

            if plan.lookup_key_monthly:
                plan.price_monthly = Decimal(str(provider.get_price_amount(plan.lookup_key_monthly)))
                plan.name = provider.get_product_name(plan.lookup_key_monthly) or plan.name

            if plan.lookup_key_yearly:
                plan.price_yearly = Decimal(str(provider.get_price_amount(plan.lookup_key_yearly)))

            print(f"synced {plan.name}: monthly=R$ {plan.price_monthly} yearly=R$ {plan.price_yearly}")

            if plan.price_monthly and plan.price_yearly:
                expected_yearly = plan.price_monthly * _EXPECTED_YEARLY_MULTIPLIER
                if plan.price_yearly != expected_yearly:
                    print(
                        f"  WARNING: {plan.name} yearly price R$ {plan.price_yearly} "
                        f"does not match monthly x {_EXPECTED_YEARLY_MULTIPLIER} (R$ {expected_yearly}) "
                        "— check for a stale lookup_key or a mispriced Stripe Price"
                    )


if __name__ == "__main__":
    main()
