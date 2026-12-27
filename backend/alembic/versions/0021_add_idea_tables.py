"""add idea tables

Revision ID: 0021
Revises: 0020
Create Date: 2026-05-22
"""
from __future__ import annotations

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "0021"
down_revision = "0020"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "ideas",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("workspace_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("description", sa.Text, nullable=False),
        sa.Column("status", sa.String(50), nullable=False, server_default="suggested"),
        sa.Column("priority", sa.String(20), nullable=False, server_default="medium"),
        sa.Column("channel_suggestions", postgresql.ARRAY(sa.String()), nullable=True),
        sa.Column("reference_url", sa.String(2048), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["workspace_id"],
            ["workspaces.id"],
            name=op.f("fk_ideas_workspace_id_workspaces"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["created_by"],
            ["users.id"],
            name=op.f("fk_ideas_created_by_users"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_ideas")),
    )
    op.create_index("ix_ideas_workspace_id", "ideas", ["workspace_id"])
    op.create_index("ix_ideas_workspace_status", "ideas", ["workspace_id", "status"])
    op.create_index("ix_ideas_workspace_priority", "ideas", ["workspace_id", "priority"])
    op.create_index("ix_ideas_workspace_created_at", "ideas", ["workspace_id", "created_at"])

    op.create_table(
        "idea_reference_files",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("idea_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("file_name", sa.String(255), nullable=False),
        sa.Column("file_type", sa.String(50), nullable=False),
        sa.Column("file_size", sa.Integer, nullable=False),
        sa.Column("s3_key", sa.String(1024), nullable=False),
        sa.Column("s3_bucket", sa.String(255), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["idea_id"],
            ["ideas.id"],
            name=op.f("fk_idea_reference_files_idea_id_ideas"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_idea_reference_files")),
        sa.UniqueConstraint("s3_key", name=op.f("uq_idea_reference_files_s3_key")),
    )
    op.create_index(
        "ix_idea_reference_files_idea_id", "idea_reference_files", ["idea_id"]
    )


def downgrade() -> None:
    op.drop_table("idea_reference_files")
    op.drop_table("ideas")
