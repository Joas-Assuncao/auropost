"""drop legacy onboarding columns: brand_voice, target_audience, goals

Revision ID: 0013
Revises: 0012
Create Date: 2026-05-17

Remove colunas legacy de onboarding_profiles substituídas por entidades estruturadas:
  - brand_voice    → voice_tones (JSONB, adicionado em 0012)
  - target_audience → tabela personas (adicionada em 0012)
  - goals          → removido sem substituto
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0013"
down_revision: str | None = "0012"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("ALTER TABLE onboarding_profiles DROP COLUMN IF EXISTS brand_voice")
    op.execute("ALTER TABLE onboarding_profiles DROP COLUMN IF EXISTS target_audience")
    op.execute("ALTER TABLE onboarding_profiles DROP COLUMN IF EXISTS goals")


def downgrade() -> None:
    op.execute(
        "ALTER TABLE onboarding_profiles ADD COLUMN IF NOT EXISTS brand_voice "
        "TEXT NOT NULL DEFAULT ''"
    )
    op.execute(
        "ALTER TABLE onboarding_profiles ADD COLUMN IF NOT EXISTS target_audience "
        "TEXT NOT NULL DEFAULT ''"
    )
    op.execute(
        "ALTER TABLE onboarding_profiles ADD COLUMN IF NOT EXISTS goals "
        "TEXT NOT NULL DEFAULT ''"
    )
