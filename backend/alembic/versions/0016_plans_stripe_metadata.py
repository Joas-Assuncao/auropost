"""add stripe lookup keys to plans, remove limit columns, seed plan rows

Revision ID: 0016
Revises: 0015
Create Date: 2026-05-18

Changes:
- plans: add stripe_lookup_key_monthly, stripe_lookup_key_yearly
- plans: drop max_workspaces, max_posts_per_month (limits live in Stripe Product metadata)
- plans: seed 3 rows (Starter, Growth, Scale)
"""

import uuid as _uuid
from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID

from alembic import op

revision: str = "0016"
down_revision: str | None = "0015"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("ALTER TABLE plans ADD COLUMN IF NOT EXISTS stripe_lookup_key_monthly VARCHAR")
    op.execute("ALTER TABLE plans ADD COLUMN IF NOT EXISTS stripe_lookup_key_yearly VARCHAR")
    op.execute("ALTER TABLE plans DROP COLUMN IF EXISTS max_workspaces")
    op.execute("ALTER TABLE plans DROP COLUMN IF EXISTS max_posts_per_month")

    plans_table = sa.table(
        "plans",
        sa.column("id", UUID(as_uuid=True)),
        sa.column("name", sa.Text),
        sa.column("price", sa.Numeric),
        sa.column("billing_cycle", sa.Text),
        sa.column("stripe_lookup_key_monthly", sa.Text),
        sa.column("stripe_lookup_key_yearly", sa.Text),
    )

    op.bulk_insert(
        plans_table,
        [
            {
                "id": _uuid.uuid4(),
                "name": "Starter",
                "price": "697.00",
                "billing_cycle": "monthly",
                "stripe_lookup_key_monthly": "starter_monthly",
                "stripe_lookup_key_yearly": "starter_yearly",
            },
            {
                "id": _uuid.uuid4(),
                "name": "Growth",
                "price": "1197.00",
                "billing_cycle": "monthly",
                "stripe_lookup_key_monthly": "growth_monthly",
                "stripe_lookup_key_yearly": "growth_yearly",
            },
            {
                "id": _uuid.uuid4(),
                "name": "Scale",
                "price": "1497.00",
                "billing_cycle": "monthly",
                "stripe_lookup_key_monthly": "scale_monthly",
                "stripe_lookup_key_yearly": "scale_yearly",
            },
        ],
    )


def downgrade() -> None:
    op.execute("DELETE FROM plans WHERE stripe_lookup_key_monthly IN ('starter_monthly', 'growth_monthly', 'scale_monthly')")
    op.execute("ALTER TABLE plans DROP COLUMN IF EXISTS stripe_lookup_key_monthly")
    op.execute("ALTER TABLE plans DROP COLUMN IF EXISTS stripe_lookup_key_yearly")
    op.execute("ALTER TABLE plans ADD COLUMN IF NOT EXISTS max_workspaces INTEGER NOT NULL DEFAULT 1")
    op.execute("ALTER TABLE plans ADD COLUMN IF NOT EXISTS max_posts_per_month INTEGER NOT NULL DEFAULT 8")
