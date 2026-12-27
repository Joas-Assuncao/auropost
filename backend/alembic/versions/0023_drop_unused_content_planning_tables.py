"""drop unused content planning tables and contents.idea_id column

Revision ID: 0023
Revises: 0022
Create Date: 2026-06-01

Remove 4 tabelas nunca utilizadas no código (fluxo de planejamento de conteúdo
que nunca foi implementado) e a coluna contents.idea_id que referenciava
content_ideas via FK morta.
"""
from __future__ import annotations

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "0023"
down_revision = "0022"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Remove índice parcial sobre contents.idea_id antes de dropar a coluna
    op.execute("DROP INDEX IF EXISTS idx_contents_idea_id")

    # Remove a coluna morta (FK → content_ideas cai junto com a coluna)
    op.drop_column("contents", "idea_id")

    # Dropar tabelas em ordem inversa de dependência de FK
    op.drop_table("planned_contents")
    op.drop_table("content_plans")
    op.drop_table("content_ideas")
    op.drop_table("content_references")


def downgrade() -> None:
    # ------------------------------------------------------------------
    # Recriar tabelas na ordem de dependência de FK
    # ------------------------------------------------------------------

    op.create_table(
        "content_references",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False, server_default=sa.text("gen_random_uuid()")),
        sa.Column("workspace_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("url", sa.Text, nullable=False),
        sa.Column("platform", sa.Text, nullable=False, server_default=""),
        sa.Column("notes", sa.Text, nullable=False, server_default=""),
        sa.Column("embedding", sa.Text, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"], ondelete="CASCADE"),
    )
    op.execute("ALTER TABLE content_references ALTER COLUMN embedding TYPE vector(1536) USING NULL")
    op.execute("CREATE INDEX idx_content_references_workspace_created ON content_references (workspace_id, created_at DESC)")
    op.execute("""
        CREATE INDEX content_reference_embedding_hnsw
            ON content_references USING hnsw (embedding vector_cosine_ops)
            WITH (m = 16, ef_construction = 64)
            WHERE embedding IS NOT NULL
    """)

    op.create_table(
        "content_ideas",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False, server_default=sa.text("gen_random_uuid()")),
        sa.Column("workspace_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("title", sa.Text, nullable=False),
        sa.Column("description", sa.Text, nullable=False, server_default=""),
        sa.Column("source", sa.String(50), nullable=False),
        sa.Column("status", sa.String(50), nullable=False, server_default="backlog"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"], ondelete="CASCADE"),
    )
    op.create_index("idx_content_ideas_workspace_status", "content_ideas", ["workspace_id", "status"])

    op.create_table(
        "content_plans",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False, server_default=sa.text("gen_random_uuid()")),
        sa.Column("workspace_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("month", sa.SmallInteger, nullable=False),
        sa.Column("year", sa.SmallInteger, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("workspace_id", "year", "month", name="uq_content_plans_workspace_month_yr"),
        sa.CheckConstraint("month BETWEEN 1 AND 12", name="ck_content_plans_month"),
        sa.CheckConstraint("year >= 2020", name="ck_content_plans_year"),
    )
    op.execute("CREATE INDEX idx_content_plans_workspace_year ON content_plans (workspace_id, year DESC)")

    op.create_table(
        "planned_contents",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False, server_default=sa.text("gen_random_uuid()")),
        sa.Column("content_plan_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("idea_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("platform", sa.String(50), nullable=False),
        sa.Column("scheduled_date", sa.DateTime(timezone=True), nullable=False),
        sa.Column("status", sa.String(50), nullable=False, server_default="scheduled"),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["content_plan_id"], ["content_plans.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["idea_id"], ["content_ideas.id"], ondelete="SET NULL"),
    )
    op.execute("CREATE INDEX idx_planned_contents_plan_scheduled ON planned_contents (content_plan_id, scheduled_date)")
    op.execute("CREATE INDEX idx_planned_contents_idea_id ON planned_contents (idea_id) WHERE idea_id IS NOT NULL")

    # Readicionar coluna contents.idea_id com FK e índice parcial
    op.add_column(
        "contents",
        sa.Column("idea_id", postgresql.UUID(as_uuid=True), nullable=True),
    )
    op.create_foreign_key(
        "fk_contents_idea_id_content_ideas",
        "contents",
        "content_ideas",
        ["idea_id"],
        ["id"],
        ondelete="SET NULL",
    )
    op.execute("CREATE INDEX idx_contents_idea_id ON contents (idea_id) WHERE idea_id IS NOT NULL")
