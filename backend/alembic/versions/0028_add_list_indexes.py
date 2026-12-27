"""add composite indexes for ideas and editorial_plans list queries

Revision ID: 0028
Revises: 0027
Create Date: 2026-07-13

Note: contents already has idx_contents_workspace_status_created (migration 0001).
This migration adds equivalent indexes for ideas and editorial_plans.
"""
from __future__ import annotations

from alembic import op

revision = "0028"
down_revision = "0027"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_index(
        "idx_ideas_workspace_status_created",
        "ideas",
        ["workspace_id", "status", "created_at"],
        postgresql_ops={"created_at": "DESC"},
    )
    op.create_index(
        "idx_editorial_plans_workspace_status_created",
        "editorial_plans",
        ["workspace_id", "status", "created_at"],
        postgresql_ops={"created_at": "DESC"},
    )


def downgrade() -> None:
    op.drop_index("idx_editorial_plans_workspace_status_created", table_name="editorial_plans")
    op.drop_index("idx_ideas_workspace_status_created", table_name="ideas")
