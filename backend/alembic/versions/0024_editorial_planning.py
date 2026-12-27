"""add editorial planning tables and content.creative_brief

Revision ID: 0024
Revises: 0023
Create Date: 2026-06-06
"""
from __future__ import annotations

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "0024"
down_revision = "0023"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # --- commemorative_dates ------------------------------------------------
    op.create_table(
        "commemorative_dates",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("month", sa.Integer, nullable=False),
        sa.Column("day", sa.Integer, nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("description", sa.Text, nullable=True),
        sa.Column("scope", sa.String(20), nullable=False, server_default="global"),
        sa.Column("niche_tag", sa.String(100), nullable=True),
        sa.Column("locale", sa.String(10), nullable=True),
        sa.Column("source", sa.String(10), nullable=False, server_default="seed"),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_commemorative_dates")),
    )
    op.create_index("ix_commemorative_dates_month_day", "commemorative_dates", ["month", "day"])
    op.create_index("ix_commemorative_dates_scope", "commemorative_dates", ["scope"])
    op.create_index("ix_commemorative_dates_niche_tag", "commemorative_dates", ["niche_tag"])

    # --- seed universal dates -----------------------------------------------
    op.execute("""
        INSERT INTO commemorative_dates (id, month, day, name, description, scope, niche_tag, locale, source)
        VALUES
            (gen_random_uuid(), 1, 1, 'Ano Novo', 'Virada de ano, celebração global.', 'global', NULL, NULL, 'seed'),
            (gen_random_uuid(), 2, 14, 'Dia dos Namorados (US)', 'Valentine''s Day, consumo de presentes e flores.', 'global', NULL, 'en', 'seed'),
            (gen_random_uuid(), 3, 8, 'Dia Internacional da Mulher', 'Data de conscientização e celebração.', 'global', NULL, NULL, 'seed'),
            (gen_random_uuid(), 5, 1, 'Dia do Trabalho', 'Feriado trabalhista em muitos países.', 'global', NULL, NULL, 'seed'),
            (gen_random_uuid(), 5, 12, 'Dia das Mães (BR)', 'Segunda maior data do varejo brasileiro.', 'global', NULL, 'pt-BR', 'seed'),
            (gen_random_uuid(), 6, 12, 'Dia dos Namorados (BR)', 'Principal data de presentes no Brasil.', 'global', NULL, 'pt-BR', 'seed'),
            (gen_random_uuid(), 8, 11, 'Dia dos Pais (BR)', 'Segunda maior data do varejo para pais.', 'global', NULL, 'pt-BR', 'seed'),
            (gen_random_uuid(), 10, 12, 'Dia das Crianças (BR)', 'Feriado e data de consumo infantil.', 'global', NULL, 'pt-BR', 'seed'),
            (gen_random_uuid(), 11, 15, 'Proclamação da República (BR)', 'Feriado nacional.', 'global', NULL, 'pt-BR', 'seed'),
            (gen_random_uuid(), 11, 25, 'Black Friday', 'Maior evento de desconto do ano.', 'global', NULL, NULL, 'seed'),
            (gen_random_uuid(), 12, 25, 'Natal', 'Maior data de consumo do ano.', 'global', NULL, NULL, 'seed'),
            (gen_random_uuid(), 12, 31, 'Réveillon', 'Encerramento do ano, balanços e metas.', 'global', NULL, NULL, 'seed'),
            (gen_random_uuid(), 3, 15, 'Dia do Consumidor', 'Foco em promoções e fidelização.', 'global', NULL, NULL, 'seed'),
            (gen_random_uuid(), 9, 7, 'Independência do Brasil', 'Feriado nacional com temática patriótica.', 'global', NULL, 'pt-BR', 'seed'),
            (gen_random_uuid(), 5, 18, 'Maio Amarelo', 'Conscientização sobre segurança no trânsito.', 'niche', 'logística', 'pt-BR', 'seed'),
            (gen_random_uuid(), 5, 18, 'Maio Amarelo', 'Conscientização sobre segurança no trânsito.', 'niche', 'transporte', 'pt-BR', 'seed')
    """)

    # --- editorial_plans ----------------------------------------------------
    op.create_table(
        "editorial_plans",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("workspace_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("organization_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("period_start", sa.Date, nullable=False),
        sa.Column("period_end", sa.Date, nullable=False),
        sa.Column("status", sa.String(20), nullable=False, server_default="pending"),
        sa.Column("title", sa.String(255), nullable=True),
        sa.Column("summary", sa.Text, nullable=True),
        sa.Column("planned_count", sa.Integer, nullable=False, server_default="0"),
        sa.Column("seen_at", sa.DateTime(timezone=True), nullable=True),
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
            name=op.f("fk_editorial_plans_workspace_id_workspaces"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["organization_id"],
            ["organizations.id"],
            name=op.f("fk_editorial_plans_organization_id_organizations"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_editorial_plans")),
    )
    op.create_index("ix_editorial_plans_workspace_id", "editorial_plans", ["workspace_id"])
    op.create_index("ix_editorial_plans_organization_id", "editorial_plans", ["organization_id"])
    op.create_index("ix_editorial_plans_period_start", "editorial_plans", ["period_start"])
    op.create_index(
        "ix_editorial_plans_workspace_unseen",
        "editorial_plans",
        ["workspace_id"],
        postgresql_where=sa.text("seen_at IS NULL AND status = 'ready'"),
    )

    # --- editorial_plan_items -----------------------------------------------
    op.create_table(
        "editorial_plan_items",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("plan_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("content_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("planned_date", sa.Date, nullable=False),
        sa.Column("position", sa.Integer, nullable=False, server_default="0"),
        sa.Column("rationale", sa.Text, nullable=True),
        sa.Column("commemorative_date_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("approval_status", sa.String(20), nullable=False, server_default="pending"),
        sa.Column("rejected_parts", postgresql.JSONB, nullable=True),
        sa.Column("revision_note", sa.Text, nullable=True),
        sa.Column("revision_count", sa.Integer, nullable=False, server_default="0"),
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
            ["plan_id"],
            ["editorial_plans.id"],
            name=op.f("fk_editorial_plan_items_plan_id_editorial_plans"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["content_id"],
            ["contents.id"],
            name=op.f("fk_editorial_plan_items_content_id_contents"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["commemorative_date_id"],
            ["commemorative_dates.id"],
            name=op.f("fk_editorial_plan_items_commemorative_date_id_commemorative_dates"),
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_editorial_plan_items")),
    )
    op.create_index("ix_editorial_plan_items_plan_id", "editorial_plan_items", ["plan_id"])
    op.create_index("ix_editorial_plan_items_content_id", "editorial_plan_items", ["content_id"])
    op.create_index("ix_editorial_plan_items_planned_date", "editorial_plan_items", ["planned_date"])

    # --- creative_brief column on contents ----------------------------------
    op.add_column(
        "contents",
        sa.Column("creative_brief", sa.Text, nullable=True),
    )


def downgrade() -> None:
    op.drop_column("contents", "creative_brief")
    op.drop_table("editorial_plan_items")
    op.drop_table("editorial_plans")
    op.drop_table("commemorative_dates")
