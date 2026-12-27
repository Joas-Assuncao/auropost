"""editorial_plans: is_trial

Revision ID: 0036
Revises: 0035
Create Date: 2026-09-19

Marca se um EditorialPlan foi gerado durante o trial (14 dias / 6 conteúdos)
ou com um plano pago (30 dias / cota do plano). Usado pelo e-mail de
"planejamento pronto" (feat-059, Step 3) para adaptar o texto ao período.
"""
from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0036"
down_revision: str | None = "0035"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "editorial_plans",
        sa.Column("is_trial", sa.Boolean(), nullable=False, server_default=sa.false()),
    )


def downgrade() -> None:
    op.drop_column("editorial_plans", "is_trial")
