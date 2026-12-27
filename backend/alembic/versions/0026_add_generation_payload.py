"""add generation_payload to contents

Revision ID: 0026
Revises: 0025
Create Date: 2026-07-01

Adiciona:
- contents.generation_payload (JSON, nullable) — payload de despacho do worker de
  imagens (slides do carrossel ou image_prompt/n do single), persistido para permitir
  retry resumível a partir da slide que falhou.
"""
from __future__ import annotations

from collections.abc import Sequence

from alembic import op

revision: str = "0026"
down_revision: str | None = "0025"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("ALTER TABLE contents ADD COLUMN IF NOT EXISTS generation_payload JSON")


def downgrade() -> None:
    op.execute("ALTER TABLE contents DROP COLUMN IF EXISTS generation_payload")
