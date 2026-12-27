"""add content_image_variants table

Revision ID: 0022
Revises: 0021
Create Date: 2026-05-26
"""
from __future__ import annotations

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "0022"
down_revision = "0021"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "content_image_variants",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("content_image_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("platform", sa.String(50), nullable=False),
        sa.Column("image_url", sa.Text, nullable=False),
        sa.Column("method", sa.String(20), nullable=False),
        sa.Column("crop_box", postgresql.JSONB, nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("NOW()"),
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(
            ["content_image_id"],
            ["content_images.id"],
            ondelete="CASCADE",
        ),
    )
    op.create_index(
        "ix_content_image_variants_image_platform",
        "content_image_variants",
        ["content_image_id", "platform"],
    )


def downgrade() -> None:
    op.drop_index("ix_content_image_variants_image_platform", table_name="content_image_variants")
    op.drop_table("content_image_variants")
