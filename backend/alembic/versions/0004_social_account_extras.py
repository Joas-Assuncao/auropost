"""social_accounts: refresh_token nullable + token_expires_at + scopes

Revision ID: 0004
Revises: 0003
Create Date: 2026-05-02

Habilita o armazenamento de tokens OAuth criptografados das integrações com
redes sociais (Instagram, Facebook, LinkedIn, X/Twitter).
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0004"
down_revision: str | None = "0003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "social_accounts",
        sa.Column("token_expires_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.add_column(
        "social_accounts",
        sa.Column("scopes", sa.Text(), nullable=True),
    )
    op.alter_column("social_accounts", "refresh_token", nullable=True)


def downgrade() -> None:
    op.alter_column("social_accounts", "refresh_token", nullable=False)
    op.drop_column("social_accounts", "scopes")
    op.drop_column("social_accounts", "token_expires_at")
