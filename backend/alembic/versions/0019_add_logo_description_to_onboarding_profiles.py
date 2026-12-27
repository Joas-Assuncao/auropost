"""add logo_description and logo_status to onboarding_profiles

Revision ID: 0019
Revises: 0018
Create Date: 2026-05-23
"""
from __future__ import annotations

import sqlalchemy as sa

from alembic import op

revision = "0019"
down_revision = "0018"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "onboarding_profiles",
        sa.Column("logo_description", sa.Text(), nullable=True),
    )
    op.add_column(
        "onboarding_profiles",
        sa.Column(
            "logo_status",
            sa.String(20),
            nullable=False,
            server_default="pending",
        ),
    )


def downgrade() -> None:
    op.drop_column("onboarding_profiles", "logo_status")
    op.drop_column("onboarding_profiles", "logo_description")
