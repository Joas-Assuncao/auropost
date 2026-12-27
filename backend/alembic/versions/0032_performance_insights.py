"""performance loop: publication metric snapshots, post_type, alert throttles

Revision ID: 0032
Revises: 0031
Create Date: 2026-08-23
"""
from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0032"
down_revision: str | None = "0031"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "publication_metric_snapshots",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "publication_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("content_publications.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "workspace_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("workspaces.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("platform", sa.String(50), nullable=False),
        sa.Column("window_key", sa.String(10), nullable=False),
        sa.Column("collected_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("reach", sa.Integer(), nullable=True),
        sa.Column("views", sa.Integer(), nullable=True),
        sa.Column("likes", sa.Integer(), nullable=True),
        sa.Column("comments", sa.Integer(), nullable=True),
        sa.Column("saves", sa.Integer(), nullable=True),
        sa.Column("shares", sa.Integer(), nullable=True),
        sa.Column("total_interactions", sa.Integer(), nullable=True),
        sa.Column("engagement_rate", sa.Numeric(6, 4), nullable=True),
        sa.Column("raw_payload", postgresql.JSONB(), nullable=True),
        sa.Column("collection_status", sa.String(20), nullable=False, server_default="ok"),
        sa.Column("error_code", sa.String(50), nullable=True),
        sa.Column("attempt_count", sa.Integer(), nullable=False, server_default="1"),
        sa.UniqueConstraint("publication_id", "window_key", name="uq_publication_metric_snapshot_window"),
    )
    op.create_index(
        "ix_pms_workspace_collected",
        "publication_metric_snapshots",
        ["workspace_id", "collected_at"],
    )
    op.create_index(
        "ix_pms_platform_status",
        "publication_metric_snapshots",
        ["platform", "collection_status"],
    )

    op.add_column("contents", sa.Column("post_type", sa.String(30), nullable=True))
    op.add_column("workspaces", sa.Column("queue_alert_sent_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("social_accounts", sa.Column("alert_sent_at", sa.DateTime(timezone=True), nullable=True))

    # Dedup: keep the most recent generating/ready plan per (workspace_id, period_start),
    # demote older duplicates to 'failed' so the partial unique index below can be created.
    op.execute(
        """
        UPDATE editorial_plans AS ep
        SET status = 'failed'
        WHERE ep.status IN ('generating', 'ready')
          AND ep.id NOT IN (
              SELECT DISTINCT ON (workspace_id, period_start) id
              FROM editorial_plans
              WHERE status IN ('generating', 'ready')
              ORDER BY workspace_id, period_start, created_at DESC
          )
        """
    )
    op.create_index(
        "uq_editorial_plan_active",
        "editorial_plans",
        ["workspace_id", "period_start"],
        unique=True,
        postgresql_where=sa.text("status IN ('generating', 'ready')"),
    )


def downgrade() -> None:
    op.drop_index("uq_editorial_plan_active", table_name="editorial_plans")
    op.drop_column("social_accounts", "alert_sent_at")
    op.drop_column("workspaces", "queue_alert_sent_at")
    op.drop_column("contents", "post_type")
    op.drop_index("ix_pms_platform_status", table_name="publication_metric_snapshots")
    op.drop_index("ix_pms_workspace_collected", table_name="publication_metric_snapshots")
    op.drop_table("publication_metric_snapshots")
