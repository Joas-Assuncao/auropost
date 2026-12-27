"""content_publications: add updated_at column

Revision ID: 0006
Revises: 0005
Create Date: 2026-05-07

Adiciona updated_at em content_publications para rastrear quando
o status foi alterado por último — necessário para o reset de stuck
no dispatcher de publicação agendada.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0006"
down_revision: str | None = "0005"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "content_publications",
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=True,
            server_default=sa.func.now(),
        ),
    )


def downgrade() -> None:
    op.drop_column("content_publications", "updated_at")
