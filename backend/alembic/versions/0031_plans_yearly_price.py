"""rename plans.price to price_monthly, add price_yearly

Revision ID: 0031
Revises: 0030
Create Date: 2026-08-09
"""
from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0031"
down_revision: str | None = "0030"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.alter_column("plans", "price", new_column_name="price_monthly")
    op.add_column("plans", sa.Column("price_yearly", sa.Numeric(10, 2), nullable=True))


def downgrade() -> None:
    op.drop_column("plans", "price_yearly")
    op.alter_column("plans", "price_monthly", new_column_name="price")
