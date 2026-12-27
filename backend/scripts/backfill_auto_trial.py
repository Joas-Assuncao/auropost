"""Backfill do trial automático para orgs que concluíram o onboarding sem ganhá-lo (one-shot).

Entre 19/09/2026 (deploy da feature) e a correção da layer `payments`, a lambda
`onboardingApi` não empacotava o SDK do Stripe. `_start_auto_trial` levantava
`ModuleNotFoundError`, o erro era engolido pelo bloco best-effort e o onboarding
concluía sem criar a Subscription. Como `_start_auto_trial` só roda quando
`workspace.onboarding_completed_at is None`, essas orgs nunca tentam de novo.

Este script encontra as orgs afetadas e cria o trial que elas deveriam ter, reusando
`start_auto_trial`. É idempotente: orgs que já têm assinatura não-terminal são puladas.

Usage:
    python -m scripts.backfill_auto_trial --env-file .env.prod
    python -m scripts.backfill_auto_trial --env-file .env.prod --apply
"""
from __future__ import annotations

import argparse
from datetime import UTC, datetime

from dotenv import load_dotenv

_DEFAULT_SINCE = "2026-09-19T02:34:00+00:00"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--env-file", default=".env", help="arquivo de env a carregar")
    parser.add_argument(
        "--since",
        default=_DEFAULT_SINCE,
        help=f"ISO datetime do deploy que introduziu o bug (default: {_DEFAULT_SINCE})",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="cria os trials de verdade; sem esta flag o script só lista (dry-run)",
    )
    return parser.parse_args()


def main() -> None:
    args = _parse_args()
    load_dotenv(args.env_file, override=True)

    from src.application.services.trial import start_auto_trial  # noqa: PLC0415
    from src.infra.database.models.legacy.organization import Workspace  # noqa: PLC0415
    from src.infra.database.models.legacy.user import (  # noqa: PLC0415
        OrganizationRole,
        OrganizationUser,
        User,
    )
    from src.infra.database.repositories.billing_plan_repository import (  # noqa: PLC0415
        BillingPlanRepository,
    )
    from src.infra.database.repositories.subscription_repository import (  # noqa: PLC0415
        SubscriptionRepository,
    )
    from src.infra.database.session import (  # noqa: PLC0415
        init_session_factory,
        session_scope,
    )
    from src.shared.config.env import DATABASE_URL  # noqa: PLC0415

    since = datetime.fromisoformat(args.since).astimezone(UTC)
    init_session_factory(DATABASE_URL)

    created = 0
    skipped = 0

    with session_scope() as session:
        subscription_repository = SubscriptionRepository(session)
        billing_plan_repository = BillingPlanRepository(session)

        workspaces = (
            session.query(Workspace)
            .filter(
                Workspace.onboarding_completed_at.isnot(None),
                Workspace.onboarding_completed_at >= since,
                Workspace.deleted_at.is_(None),
            )
            .order_by(Workspace.onboarding_completed_at)
            .all()
        )

        seen_orgs: set = set()
        for workspace in workspaces:
            org_id = workspace.organization_id
            if org_id in seen_orgs:
                continue
            seen_orgs.add(org_id)

            if subscription_repository.find_non_terminal_for_org(org_id):
                print(f"skip org={org_id} ({workspace.name}): ja tem assinatura nao-terminal")
                skipped += 1
                continue

            owner_email = (
                session.query(User.email)
                .join(OrganizationUser, OrganizationUser.user_id == User.id)
                .filter(
                    OrganizationUser.organization_id == org_id,
                    OrganizationUser.role == OrganizationRole.owner.value,
                )
                .order_by(OrganizationUser.created_at)
                .scalar()
            )
            if not owner_email:
                print(f"SKIP org={org_id} ({workspace.name}): sem owner com email")
                skipped += 1
                continue

            if not args.apply:
                print(
                    f"[dry-run] criaria trial para org={org_id} ({workspace.name}) "
                    f"owner={owner_email} concluiu={workspace.onboarding_completed_at.isoformat()}"
                )
                created += 1
                continue

            trial_end = start_auto_trial(
                session, subscription_repository, billing_plan_repository, org_id, owner_email
            )
            if trial_end is None:
                print(f"FALHOU org={org_id} ({workspace.name}) owner={owner_email} — ver log acima")
                skipped += 1
                continue

            session.flush()
            print(
                f"criado trial para org={org_id} ({workspace.name}) "
                f"owner={owner_email} trial_end={trial_end.date().isoformat()}"
            )
            created += 1

        if not args.apply:
            session.rollback()

    mode = "seriam criados" if not args.apply else "criados"
    print(f"\n{created} trials {mode}, {skipped} pulados.")


if __name__ == "__main__":
    main()
