"""generalize billing provider columns (remove stripe-specific names)

Revision ID: 0020
Revises: 0019
Create Date: 2026-05-25
"""
from __future__ import annotations

import sqlalchemy as sa

from alembic import op

revision = "0020"
down_revision = "0019"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # plans: rename stripe_lookup_key_* → lookup_key_*
    op.alter_column("plans", "stripe_lookup_key_monthly", new_column_name="lookup_key_monthly")
    op.alter_column("plans", "stripe_lookup_key_yearly", new_column_name="lookup_key_yearly")

    # subscriptions: add payment_provider column
    op.add_column(
        "subscriptions",
        sa.Column("payment_provider", sa.String(50), nullable=True),
    )
    op.execute("UPDATE subscriptions SET payment_provider = 'stripe'")
    op.alter_column("subscriptions", "payment_provider", nullable=False)

    # subscriptions: rename stripe_customer_id → external_customer_id
    op.alter_column("subscriptions", "stripe_customer_id", new_column_name="external_customer_id")

    # subscriptions: rename stripe_subscription_id → external_subscription_id
    op.alter_column(
        "subscriptions",
        "stripe_subscription_id",
        new_column_name="external_subscription_id",
    )


def downgrade() -> None:
    op.alter_column("subscriptions", "external_subscription_id", new_column_name="stripe_subscription_id")
    op.alter_column("subscriptions", "external_customer_id", new_column_name="stripe_customer_id")
    op.drop_column("subscriptions", "payment_provider")
    op.alter_column("plans", "lookup_key_yearly", new_column_name="stripe_lookup_key_yearly")
    op.alter_column("plans", "lookup_key_monthly", new_column_name="stripe_lookup_key_monthly")
