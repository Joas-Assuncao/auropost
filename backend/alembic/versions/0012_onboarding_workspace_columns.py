"""onboarding: workspace columns + onboarding_profiles JSONB fields + personas + demo_contents

Revision ID: 0012
Revises: 0011
Create Date: 2026-05-08

Adiciona colunas de onboarding ao workspace e perfil, e cria as tabelas de suporte:
- workspaces: logo_url, site_url, instagram_url, timezone, onboarding_step, onboarding_completed_at
- onboarding_profiles: voice_tones, color_palette, visual_style, approved_vocabulary,
  forbidden_terms, positioning, ai_generated_fields, analysis_status
- personas: nova tabela para público-alvo
- demo_contents: nova tabela para peças demo geradas pela IA
"""
from collections.abc import Sequence

from alembic import op

revision: str = "0012"
down_revision: str | None = "0011"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # workspaces — onboarding columns
    op.execute("ALTER TABLE workspaces ADD COLUMN IF NOT EXISTS logo_url TEXT")
    op.execute("ALTER TABLE workspaces ADD COLUMN IF NOT EXISTS site_url TEXT")
    op.execute("ALTER TABLE workspaces ADD COLUMN IF NOT EXISTS instagram_url TEXT")
    op.execute(
        "ALTER TABLE workspaces ADD COLUMN IF NOT EXISTS timezone VARCHAR(100) "
        "NOT NULL DEFAULT 'UTC'"
    )
    op.execute(
        "ALTER TABLE workspaces ADD COLUMN IF NOT EXISTS onboarding_step INTEGER "
        "NOT NULL DEFAULT 0"
    )
    op.execute(
        "ALTER TABLE workspaces ADD COLUMN IF NOT EXISTS onboarding_completed_at TIMESTAMPTZ"
    )

    # onboarding_profiles — Brand DNA structured fields
    op.execute(
        "ALTER TABLE onboarding_profiles ADD COLUMN IF NOT EXISTS voice_tones JSONB"
    )
    op.execute(
        "ALTER TABLE onboarding_profiles ADD COLUMN IF NOT EXISTS color_palette JSONB"
    )
    op.execute(
        "ALTER TABLE onboarding_profiles ADD COLUMN IF NOT EXISTS visual_style VARCHAR(100)"
    )
    op.execute(
        "ALTER TABLE onboarding_profiles ADD COLUMN IF NOT EXISTS approved_vocabulary JSONB"
    )
    op.execute(
        "ALTER TABLE onboarding_profiles ADD COLUMN IF NOT EXISTS forbidden_terms JSONB"
    )
    op.execute(
        "ALTER TABLE onboarding_profiles ADD COLUMN IF NOT EXISTS positioning TEXT"
    )
    op.execute(
        "ALTER TABLE onboarding_profiles ADD COLUMN IF NOT EXISTS ai_generated_fields JSONB"
    )
    op.execute(
        "ALTER TABLE onboarding_profiles ADD COLUMN IF NOT EXISTS analysis_status "
        "VARCHAR(20) NOT NULL DEFAULT 'pending'"
    )

    # personas — new table
    op.execute("""
        CREATE TABLE IF NOT EXISTS personas (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            workspace_id UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
            name VARCHAR(255) NOT NULL,
            description TEXT NOT NULL DEFAULT '',
            age_range VARCHAR(50),
            preferred_channels JSONB,
            pain_points JSONB,
            is_ai_generated BOOLEAN NOT NULL DEFAULT false,
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        )
    """)
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_personas_workspace_id ON personas(workspace_id)"
    )

    # demo_contents — new table
    op.execute("""
        CREATE TABLE IF NOT EXISTS demo_contents (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            workspace_id UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
            content_type VARCHAR(20) NOT NULL,
            body TEXT NOT NULL DEFAULT '',
            status VARCHAR(20) NOT NULL DEFAULT 'draft',
            version INTEGER NOT NULL DEFAULT 1,
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        )
    """)
    op.execute(
        "CREATE INDEX IF NOT EXISTS idx_demo_contents_workspace_id "
        "ON demo_contents(workspace_id)"
    )


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS demo_contents")
    op.execute("DROP TABLE IF EXISTS personas")

    op.drop_column("onboarding_profiles", "analysis_status")
    op.drop_column("onboarding_profiles", "ai_generated_fields")
    op.drop_column("onboarding_profiles", "positioning")
    op.drop_column("onboarding_profiles", "forbidden_terms")
    op.drop_column("onboarding_profiles", "approved_vocabulary")
    op.drop_column("onboarding_profiles", "visual_style")
    op.drop_column("onboarding_profiles", "color_palette")
    op.drop_column("onboarding_profiles", "voice_tones")

    op.drop_column("workspaces", "onboarding_completed_at")
    op.drop_column("workspaces", "onboarding_step")
    op.drop_column("workspaces", "timezone")
    op.drop_column("workspaces", "instagram_url")
    op.drop_column("workspaces", "site_url")
    op.drop_column("workspaces", "logo_url")
