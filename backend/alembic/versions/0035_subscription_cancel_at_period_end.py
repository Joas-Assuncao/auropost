"""subscriptions: cancel_at_period_end, cancel_at

Revision ID: 0035
Revises: 0034
Create Date: 2026-09-19

Adiciona suporte a cancelamento agendado (feat-059, Step 6): quando o usuário
cancela no portal do Stripe, a assinatura continua `active` até o fim do
período corrente, com `cancel_at_period_end=true` e `cancel_at` apontando
para a data de encerramento. Sem esses campos persistidos, a UI não tinha
como diferenciar uma assinatura ativa normal de uma que vai encerrar.
"""
from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0035"
down_revision: str | None = "0034"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "subscriptions",
        sa.Column(
            "cancel_at_period_end", sa.Boolean(), nullable=False, server_default=sa.false()
        ),
    )
    op.add_column(
        "subscriptions",
        sa.Column("cancel_at", sa.DateTime(timezone=True), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("subscriptions", "cancel_at")
    op.drop_column("subscriptions", "cancel_at_period_end")
