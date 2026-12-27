"""initial schema: postgres + pgvector

Revision ID: 0001
Revises:
Create Date: 2026-04-07

Cria o schema completo do Auropost: extensões, enums, 18 tabelas,
índices B-tree/compostos/parciais e índices HNSW para embeddings.

Para aplicar:
    DATABASE_URL=postgresql+psycopg://... alembic upgrade head

Para gerar SQL sem conectar (review):
    DATABASE_URL=postgresql+psycopg://... alembic upgrade head --sql
"""
from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB, UUID

from alembic import op

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # ------------------------------------------------------------------
    # EXTENSÕES
    # ------------------------------------------------------------------
    op.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto")
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    op.execute("CREATE EXTENSION IF NOT EXISTS moddatetime")

    # ------------------------------------------------------------------
    # TABELAS — ordem de dependência de FK
    # ------------------------------------------------------------------

    op.create_table(
        "users",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("email", sa.Text, nullable=False),
        sa.Column("name", sa.Text, nullable=False),
        sa.Column("password_hash", sa.Text, nullable=True),
        sa.Column("google_id", sa.Text, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
    )

    op.create_table(
        "organizations",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("name", sa.Text, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
    )

    op.create_table(
        "organization_users",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("organization_id", UUID(as_uuid=True), sa.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("role", sa.String(50), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
    )

    op.create_table(
        "workspaces",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("organization_id", UUID(as_uuid=True), sa.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.Text, nullable=False),
        sa.Column("industry", sa.Text, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
    )

    op.create_table(
        "onboarding_profiles",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("workspace_id", UUID(as_uuid=True), sa.ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("business_description", sa.Text, nullable=False, server_default=""),
        sa.Column("products_services", sa.Text, nullable=False, server_default=""),
        sa.Column("brand_voice", sa.Text, nullable=False, server_default=""),
        sa.Column("target_audience", sa.Text, nullable=False, server_default=""),
        sa.Column("goals", sa.Text, nullable=False, server_default=""),
        sa.Column("competitors", sa.Text, nullable=False, server_default=""),
        sa.Column("embedding", sa.Text, nullable=True),  # tipo vector(1536) aplicado via op.execute abaixo
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
    )
    op.execute("ALTER TABLE onboarding_profiles ALTER COLUMN embedding TYPE vector(1536) USING NULL")

    op.create_table(
        "plans",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("name", sa.Text, nullable=False),
        sa.Column("price", sa.Numeric(10, 2), nullable=False),
        sa.Column("billing_cycle", sa.String(50), nullable=False),
        sa.Column("max_workspaces", sa.Integer, nullable=False),
        sa.Column("max_posts_per_month", sa.Integer, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
    )

    op.create_table(
        "subscriptions",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("organization_id", UUID(as_uuid=True), sa.ForeignKey("organizations.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("plan_id", UUID(as_uuid=True), sa.ForeignKey("plans.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("stripe_customer_id", sa.Text, nullable=False),
        sa.Column("stripe_subscription_id", sa.Text, nullable=False, unique=True),
        sa.Column("status", sa.String(50), nullable=False),
        sa.Column("current_period_start", sa.DateTime(timezone=True), nullable=False),
        sa.Column("current_period_end", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
    )

    op.create_table(
        "subscription_events",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("subscription_id", UUID(as_uuid=True), sa.ForeignKey("subscriptions.id", ondelete="CASCADE"), nullable=False),
        sa.Column("type", sa.String(50), nullable=False),
        sa.Column("data", JSONB, nullable=False, server_default=sa.text("'{}'")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
    )

    op.create_table(
        "usages",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("organization_id", UUID(as_uuid=True), sa.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("metric", sa.Text, nullable=False),
        sa.Column("value", sa.Integer, nullable=False, server_default=sa.text("0")),
        sa.Column("period", sa.Date, nullable=False),
        sa.UniqueConstraint("organization_id", "metric", "period", name="uq_usages_org_metric_period"),
    )

    op.create_table(
        "social_accounts",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("workspace_id", UUID(as_uuid=True), sa.ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False),
        sa.Column("platform", sa.String(50), nullable=False),
        sa.Column("username", sa.Text, nullable=False),
        sa.Column("external_id", sa.Text, nullable=False),
        sa.Column("access_token", sa.Text, nullable=False),
        sa.Column("refresh_token", sa.Text, nullable=False),
        sa.Column("connected_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint("platform", "external_id", name="uq_social_accounts_platform_ext"),
    )

    op.create_table(
        "content_references",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("workspace_id", UUID(as_uuid=True), sa.ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False),
        sa.Column("url", sa.Text, nullable=False),
        sa.Column("platform", sa.Text, nullable=False, server_default=""),
        sa.Column("notes", sa.Text, nullable=False, server_default=""),
        sa.Column("embedding", sa.Text, nullable=True),  # tipo vector(1536) aplicado abaixo
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
    )
    op.execute("ALTER TABLE content_references ALTER COLUMN embedding TYPE vector(1536) USING NULL")

    op.create_table(
        "content_ideas",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("workspace_id", UUID(as_uuid=True), sa.ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.Text, nullable=False),
        sa.Column("description", sa.Text, nullable=False, server_default=""),
        sa.Column("source", sa.String(50), nullable=False),
        sa.Column("status", sa.String(50), nullable=False, server_default="backlog"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
    )

    op.create_table(
        "content_plans",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("workspace_id", UUID(as_uuid=True), sa.ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False),
        sa.Column("month", sa.SmallInteger, nullable=False),
        sa.Column("year", sa.SmallInteger, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.UniqueConstraint("workspace_id", "year", "month", name="uq_content_plans_workspace_month_yr"),
        sa.CheckConstraint("month BETWEEN 1 AND 12", name="ck_content_plans_month"),
        sa.CheckConstraint("year >= 2020", name="ck_content_plans_year"),
    )

    op.create_table(
        "planned_contents",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("content_plan_id", UUID(as_uuid=True), sa.ForeignKey("content_plans.id", ondelete="CASCADE"), nullable=False),
        sa.Column("idea_id", UUID(as_uuid=True), sa.ForeignKey("content_ideas.id", ondelete="SET NULL"), nullable=True),
        sa.Column("platform", sa.String(50), nullable=False),
        sa.Column("scheduled_date", sa.DateTime(timezone=True), nullable=False),
        sa.Column("status", sa.String(50), nullable=False, server_default="scheduled"),
    )

    op.create_table(
        "contents",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("workspace_id", UUID(as_uuid=True), sa.ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False),
        sa.Column("idea_id", UUID(as_uuid=True), sa.ForeignKey("content_ideas.id", ondelete="SET NULL"), nullable=True),
        sa.Column("title", sa.Text, nullable=False),
        sa.Column("caption", sa.Text, nullable=False, server_default=""),
        sa.Column("status", sa.String(50), nullable=False, server_default="draft"),
        sa.Column("created_by", UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("caption_embedding", sa.Text, nullable=True),  # tipo vector(1536) aplicado abaixo
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.execute("ALTER TABLE contents ALTER COLUMN caption_embedding TYPE vector(1536) USING NULL")

    op.create_table(
        "content_versions",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("content_id", UUID(as_uuid=True), sa.ForeignKey("contents.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.Text, nullable=False),
        sa.Column("caption", sa.Text, nullable=False, server_default=""),
        sa.Column("version", sa.Integer, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.UniqueConstraint("content_id", "version", name="uq_content_versions_version"),
    )

    op.create_table(
        "content_images",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("content_id", UUID(as_uuid=True), sa.ForeignKey("contents.id", ondelete="CASCADE"), nullable=False),
        sa.Column("image_url", sa.Text, nullable=False),
        sa.Column("generation_prompt", sa.Text, nullable=False, server_default=""),
        sa.Column("model", sa.Text, nullable=False, server_default=""),
        sa.Column("selected", sa.Boolean, nullable=False, server_default=sa.text("FALSE")),
    )

    op.create_table(
        "content_publications",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("content_id", UUID(as_uuid=True), sa.ForeignKey("contents.id", ondelete="CASCADE"), nullable=False),
        sa.Column("social_account_id", UUID(as_uuid=True), sa.ForeignKey("social_accounts.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("scheduled_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("external_post_id", sa.Text, nullable=True),
        sa.Column("status", sa.String(50), nullable=False, server_default="scheduled"),
    )

    # ------------------------------------------------------------------
    # TRIGGERS: updated_at automático
    # ------------------------------------------------------------------
    for table in ("users", "organizations", "workspaces", "onboarding_profiles",
                  "subscriptions", "content_ideas", "contents"):
        op.execute(f"""
            CREATE TRIGGER trg_{table}_updated_at
                BEFORE UPDATE ON {table}
                FOR EACH ROW EXECUTE FUNCTION moddatetime(updated_at)
        """)

    # ------------------------------------------------------------------
    # ÍNDICES B-TREE / COMPOSTOS / PARCIAIS
    # ------------------------------------------------------------------

    # users
    op.create_index("uq_users_email", "users", ["email"], unique=True)
    op.execute("CREATE UNIQUE INDEX uq_users_google_id ON users (google_id) WHERE google_id IS NOT NULL")

    # organization_users
    op.create_index("uq_organization_users_org_user", "organization_users", ["organization_id", "user_id"], unique=True)
    op.create_index("idx_organization_users_user_id", "organization_users", ["user_id"])

    # workspaces
    op.execute("CREATE INDEX idx_workspaces_organization_id ON workspaces (organization_id) WHERE deleted_at IS NULL")

    # subscriptions
    op.create_index("idx_subscriptions_organization_id", "subscriptions", ["organization_id"])

    # subscription_events
    op.execute("CREATE INDEX idx_subscription_events_subscription_created ON subscription_events (subscription_id, created_at DESC)")

    # social_accounts
    op.execute("CREATE INDEX idx_social_accounts_workspace_id ON social_accounts (workspace_id) WHERE deleted_at IS NULL")

    # content_references
    op.execute("CREATE INDEX idx_content_references_workspace_created ON content_references (workspace_id, created_at DESC)")

    # content_ideas
    op.create_index("idx_content_ideas_workspace_status", "content_ideas", ["workspace_id", "status"])

    # content_plans
    op.execute("CREATE INDEX idx_content_plans_workspace_year ON content_plans (workspace_id, year DESC)")

    # planned_contents
    op.execute("CREATE INDEX idx_planned_contents_plan_scheduled ON planned_contents (content_plan_id, scheduled_date)")
    op.execute("CREATE INDEX idx_planned_contents_idea_id ON planned_contents (idea_id) WHERE idea_id IS NOT NULL")

    # contents
    op.execute("CREATE INDEX idx_contents_workspace_status_created ON contents (workspace_id, status, created_at DESC) WHERE deleted_at IS NULL")
    op.execute("CREATE INDEX idx_contents_idea_id ON contents (idea_id) WHERE idea_id IS NOT NULL")
    op.create_index("idx_contents_created_by", "contents", ["created_by"])

    # content_images
    op.create_index("idx_content_images_content_id", "content_images", ["content_id"])
    op.execute("CREATE UNIQUE INDEX uq_content_images_one_selected ON content_images (content_id) WHERE selected = TRUE")

    # content_publications
    op.create_index("idx_content_publications_content_id", "content_publications", ["content_id"])
    op.execute("CREATE INDEX idx_content_publications_social_scheduled ON content_publications (social_account_id, scheduled_at) WHERE scheduled_at IS NOT NULL")
    op.execute("CREATE UNIQUE INDEX uq_content_publications_ext_post_id ON content_publications (social_account_id, external_post_id) WHERE external_post_id IS NOT NULL")

    # ------------------------------------------------------------------
    # ÍNDICES HNSW (pgvector) — busca por proximidade / cosine similarity
    # ------------------------------------------------------------------
    op.execute("""
        CREATE INDEX content_caption_embedding_hnsw
            ON contents USING hnsw (caption_embedding vector_cosine_ops)
            WITH (m = 16, ef_construction = 64)
            WHERE caption_embedding IS NOT NULL
    """)
    op.execute("""
        CREATE INDEX content_reference_embedding_hnsw
            ON content_references USING hnsw (embedding vector_cosine_ops)
            WITH (m = 16, ef_construction = 64)
            WHERE embedding IS NOT NULL
    """)
    op.execute("""
        CREATE INDEX onboarding_profile_embedding_hnsw
            ON onboarding_profiles USING hnsw (embedding vector_cosine_ops)
            WITH (m = 16, ef_construction = 64)
            WHERE embedding IS NOT NULL
    """)


def downgrade() -> None:
    # ------------------------------------------------------------------
    # Drop em ordem inversa de dependência de FK
    # ------------------------------------------------------------------
    op.drop_table("content_publications")
    op.drop_table("content_images")
    op.drop_table("content_versions")
    op.drop_table("contents")
    op.drop_table("planned_contents")
    op.drop_table("content_plans")
    op.drop_table("content_ideas")
    op.drop_table("content_references")
    op.drop_table("social_accounts")
    op.drop_table("usages")
    op.drop_table("subscription_events")
    op.drop_table("subscriptions")
    op.drop_table("plans")
    op.drop_table("onboarding_profiles")
    op.drop_table("workspaces")
    op.drop_table("organization_users")
    op.drop_table("organizations")
    op.drop_table("users")

    # Extensões (opcional — só remove se não houver outros dependentes)
    op.execute("DROP EXTENSION IF EXISTS moddatetime")
    op.execute("DROP EXTENSION IF EXISTS vector")
    op.execute("DROP EXTENSION IF EXISTS pgcrypto")
