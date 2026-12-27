"""add contents.user_prompt and content_image_variants.model

Revision ID: 0033
Revises: 0032
Create Date: 2026-09-12

Adiciona:
- contents.user_prompt (Text, nullable) — texto original digitado pelo usuário
  ao disparar a geração (campo `topic` do request), persistido para auditoria
  e para permitir reexibir/reusar o pedido original. Coluna aditiva, sem
  backfill (conteúdo pré-existente fica com user_prompt NULL).
- content_image_variants.model (String, nullable) — modelo de IA que gerou a
  variante quando o método foi 'outpaint' (NULL para 'smartcrop'/'manual',
  que não chamam modelo de imagem). Permite auditar custo por variante.
"""
from __future__ import annotations

from collections.abc import Sequence

from alembic import op

revision: str = "0033"
down_revision: str | None = "0032"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("ALTER TABLE contents ADD COLUMN IF NOT EXISTS user_prompt TEXT")
    op.execute("ALTER TABLE content_image_variants ADD COLUMN IF NOT EXISTS model VARCHAR")


def downgrade() -> None:
    op.execute("ALTER TABLE content_image_variants DROP COLUMN IF EXISTS model")
    op.execute("ALTER TABLE contents DROP COLUMN IF EXISTS user_prompt")
