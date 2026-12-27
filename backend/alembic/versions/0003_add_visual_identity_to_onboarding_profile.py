"""add visual_identity to onboarding_profiles

Revision ID: 0003
Revises: 0002
Create Date: 2026-04-24

Adiciona a coluna visual_identity (Text, not null, default "") em onboarding_profiles
para persistir o DNA visual derivado do onboarding de cada workspace, usado na montagem
determinística do image_prompt na geração de conteúdo.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0003"
down_revision: str | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "onboarding_profiles",
        sa.Column("visual_identity", sa.Text(), nullable=False, server_default=""),
    )


def downgrade() -> None:
    op.drop_column("onboarding_profiles", "visual_identity")
