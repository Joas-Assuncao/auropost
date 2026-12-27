"""add body and doc_metadata to contents

Revision ID: 0029
Revises: 0028
Create Date: 2026-08-02

Adiciona:
- contents.body (Text, nullable) — corpo longo em Markdown para formatos
  textuais (artigo de blog, e-mail, roteiro de vídeo). `caption` continua
  sendo o texto social curto.
- contents.doc_metadata (JSONB, nullable) — payload estruturado específico
  por formato (meta_description, slug, subject, preheader, beats do
  roteiro, keywords, etc.). Colunas aditivas, sem backfill.
"""
from __future__ import annotations

from collections.abc import Sequence

from alembic import op

revision: str = "0029"
down_revision: str | None = "0028"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("ALTER TABLE contents ADD COLUMN IF NOT EXISTS body TEXT")
    op.execute("ALTER TABLE contents ADD COLUMN IF NOT EXISTS doc_metadata JSONB")


def downgrade() -> None:
    op.execute("ALTER TABLE contents DROP COLUMN IF EXISTS doc_metadata")
    op.execute("ALTER TABLE contents DROP COLUMN IF EXISTS body")
