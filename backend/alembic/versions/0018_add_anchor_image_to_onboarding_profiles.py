"""add anchor image columns to onboarding_profiles

Revision ID: 0018
Revises: 0017
Create Date: 2026-05-22
"""
from __future__ import annotations

import sqlalchemy as sa

from alembic import op

revision = "0018"
down_revision = "0017"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "onboarding_profiles",
        sa.Column("anchor_image_url", sa.Text(), nullable=True),
    )
    op.add_column(
        "onboarding_profiles",
        sa.Column("anchor_description", sa.Text(), nullable=True),
    )
    op.add_column(
        "onboarding_profiles",
        sa.Column(
            "anchor_status",
            sa.String(20),
            nullable=False,
            server_default="pending",
        ),
    )


def downgrade() -> None:
    op.drop_column("onboarding_profiles", "anchor_status")
    op.drop_column("onboarding_profiles", "anchor_description")
    op.drop_column("onboarding_profiles", "anchor_image_url")
