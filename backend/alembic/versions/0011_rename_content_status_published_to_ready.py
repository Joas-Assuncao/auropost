"""contents: rename status 'published' to 'ready'

Revision ID: 0011
Revises: 0010
Create Date: 2026-05-14

- ContentStatus.published renomeado para ContentStatus.ready para diferenciar
  "conteúdo finalizado/pronto para agendar" de "publicado de fato em rede social".
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0011"
down_revision: str | None = "0010"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("UPDATE contents SET status = 'ready' WHERE status = 'published'")


def downgrade() -> None:
    op.execute("UPDATE contents SET status = 'published' WHERE status = 'ready'")
