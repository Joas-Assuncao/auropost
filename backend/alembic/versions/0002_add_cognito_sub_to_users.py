"""add cognito_sub to users

Revision ID: 0002
Revises: 0001
Create Date: 2026-04-12

Adiciona a coluna cognito_sub (nullable, unique) na tabela users para
vincular o registro Cognito ao row do banco sem depender de lookup por email.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("users", sa.Column("cognito_sub", sa.Text, nullable=True))
    # Índice parcial: garante unicidade apenas onde o valor está preenchido,
    # sem bloquear usuários Google que não têm cognito_sub.
    op.execute(
        "CREATE UNIQUE INDEX uq_users_cognito_sub "
        "ON users (cognito_sub) "
        "WHERE cognito_sub IS NOT NULL"
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS uq_users_cognito_sub")
    op.drop_column("users", "cognito_sub")
