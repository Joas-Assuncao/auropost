"""add visual_format to contents and visual_preference to onboarding_profiles

Revision ID: 0015
Revises: 0014
Create Date: 2026-05-18

Adiciona:
- contents.concept (TEXT) — conceito criativo para uso no histórico de geração
- contents.visual_format (VARCHAR 30) — formato da imagem gerada (editorial_photo | typographic_design | mixed_media)
- onboarding_profiles.visual_preference (VARCHAR 30, default 'auto') — preferência de formato visual da marca
"""
from collections.abc import Sequence

from alembic import op

revision: str = "0015"
down_revision: str | None = "0014"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("ALTER TABLE contents ADD COLUMN IF NOT EXISTS concept TEXT")
    op.execute("ALTER TABLE contents ADD COLUMN IF NOT EXISTS visual_format VARCHAR(30)")
    op.execute(
        "ALTER TABLE onboarding_profiles ADD COLUMN IF NOT EXISTS visual_preference VARCHAR(30) NOT NULL DEFAULT 'auto'"
    )


def downgrade() -> None:
    op.execute("ALTER TABLE contents DROP COLUMN IF EXISTS concept")
    op.execute("ALTER TABLE contents DROP COLUMN IF EXISTS visual_format")
    op.execute("ALTER TABLE onboarding_profiles DROP COLUMN IF EXISTS visual_preference")
