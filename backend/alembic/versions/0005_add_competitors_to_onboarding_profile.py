"""add competitors to onboarding_profiles

Revision ID: 0005
Revises: 0004
Create Date: 2026-05-07

Adiciona a coluna competitors (Text, not null, default "") em onboarding_profiles.
A coluna já existe no modelo ORM e na migration inicial (0001), mas o banco foi
provisionado antes desta coluna ser incluída na schema.
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0005"
down_revision: str | None = "0004"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute(
        "ALTER TABLE onboarding_profiles ADD COLUMN IF NOT EXISTS competitors "
        "TEXT NOT NULL DEFAULT ''"
    )


def downgrade() -> None:
    op.execute("ALTER TABLE onboarding_profiles DROP COLUMN IF EXISTS competitors")
