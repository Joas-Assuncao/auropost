"""editorial_plan_items: briefing_revision_count

Revision ID: 0037
Revises: 0036
Create Date: 2026-09-19

Contador específico de quantas vezes o briefing de um item foi refeito
(subconjunto de `revision_count`, que conta qualquer parte revisada).
Usado para liberar o replanejamento por feedback (feat-059, Step 5): depois
de 2 revisões de briefing no mesmo item, o usuário pode enviar um texto para
refazer os itens pendentes do plano.
"""
from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0037"
down_revision: str | None = "0036"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "editorial_plan_items",
        sa.Column("briefing_revision_count", sa.Integer(), nullable=False, server_default="0"),
    )


def downgrade() -> None:
    op.drop_column("editorial_plan_items", "briefing_revision_count")
