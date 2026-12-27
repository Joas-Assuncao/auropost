"""social_accounts: trocar unique constraint global por partial unique index

Revision ID: 0010
Revises: 0009
Create Date: 2026-05-10

A constraint `uq_social_accounts_platform_ext` era global em (platform, external_id),
ignorando `deleted_at`. Após desconectar uma conta (soft-delete), tentar reconectar
a mesma conta IG falhava com UniqueViolation porque o registro antigo continuava
ocupando o slot. Substituído por partial unique index que só vale para registros
vivos (deleted_at IS NULL), seguindo o padrão já usado em idx_social_accounts_workspace_id.
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0010"
down_revision: str | None = "0009"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.drop_constraint(
        "uq_social_accounts_platform_ext", "social_accounts", type_="unique"
    )
    op.execute(
        "CREATE UNIQUE INDEX uq_social_accounts_platform_ext "
        "ON social_accounts (platform, external_id) "
        "WHERE deleted_at IS NULL"
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS uq_social_accounts_platform_ext")
    op.create_unique_constraint(
        "uq_social_accounts_platform_ext",
        "social_accounts",
        ["platform", "external_id"],
    )
