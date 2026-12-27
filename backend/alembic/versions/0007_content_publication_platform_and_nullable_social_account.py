"""content_publications: add platform column and make social_account_id nullable

Revision ID: 0007
Revises: 0006
Create Date: 2026-05-09

- Adiciona coluna platform (VARCHAR 50, NOT NULL, default '') que estava declarada
  no modelo SQLAlchemy mas ausente no banco — causava UndefinedColumn no GET /schedules.
- Torna social_account_id nullable para alinhar ao modelo (publications podem existir
  antes de um social account ser vinculado durante o agendamento).
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0007"
down_revision: str | None = "0006"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "content_publications",
        sa.Column("platform", sa.String(50), nullable=False, server_default=""),
    )
    op.alter_column("content_publications", "social_account_id", nullable=True)


def downgrade() -> None:
    op.drop_column("content_publications", "platform")
    op.alter_column("content_publications", "social_account_id", nullable=False)
