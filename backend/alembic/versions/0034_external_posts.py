"""external posts sync: external_posts, external_post_metric_snapshots, social_accounts.external_posts_synced_at

Revision ID: 0034
Revises: 0033
Create Date: 2026-09-13

Adiciona o suporte a importação de posts publicados no Instagram fora do
Auropost (feat-057):
- external_posts — um post por (social_account_id, external_post_id),
  independente de Content/ContentPublication.
- external_post_metric_snapshots — snapshot 1:1 por post (sobrescrito a cada
  refresh mensal, sem conceito de janela relativa como os posts do Auropost).
- social_accounts.external_posts_synced_at — marca o último ciclo de sync,
  usado pelo orquestrador diário para selecionar contas vencidas (>30 dias).
"""
from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0034"
down_revision: str | None = "0033"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "external_posts",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "workspace_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("workspaces.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "social_account_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("social_accounts.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("platform", sa.String(50), nullable=False),
        sa.Column("external_post_id", sa.String(), nullable=False),
        sa.Column("permalink", sa.Text(), nullable=True),
        sa.Column("media_type", sa.String(30), nullable=True),
        sa.Column("caption", sa.Text(), nullable=True),
        sa.Column("posted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("imported_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint(
            "social_account_id", "external_post_id", name="uq_external_posts_social_account_id"
        ),
    )
    op.create_index(
        "ix_external_posts_workspace",
        "external_posts",
        ["workspace_id"],
    )

    op.create_table(
        "external_post_metric_snapshots",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "external_post_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("external_posts.id", ondelete="CASCADE"),
            nullable=False,
            unique=True,
        ),
        sa.Column(
            "workspace_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("workspaces.id", ondelete="CASCADE"),
            nullable=False,
        ),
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
        sa.Column("collected_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index(
        "ix_epms_workspace_collected",
        "external_post_metric_snapshots",
        ["workspace_id", "collected_at"],
    )

    op.add_column(
        "social_accounts",
        sa.Column("external_posts_synced_at", sa.DateTime(timezone=True), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("social_accounts", "external_posts_synced_at")
    op.drop_index("ix_epms_workspace_collected", table_name="external_post_metric_snapshots")
    op.drop_table("external_post_metric_snapshots")
    op.drop_index("ix_external_posts_workspace", table_name="external_posts")
    op.drop_table("external_posts")
