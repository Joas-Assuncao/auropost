"""add failure_code to contents

Revision ID: 0030
Revises: 0029
Create Date: 2026-08-08

Adiciona:
- contents.failure_code (String(50), nullable) — código de erro estável
  (ver shared/errors/codes.py) gravado pelo worker de geração quando
  status vira 'failed', para o frontend traduzir o motivo real da falha
  em vez de uma mensagem genérica. Coluna aditiva, sem backfill.
"""
from __future__ import annotations

from collections.abc import Sequence

from alembic import op

revision: str = "0030"
down_revision: str | None = "0029"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("ALTER TABLE contents ADD COLUMN IF NOT EXISTS failure_code VARCHAR(50)")


def downgrade() -> None:
    op.execute("ALTER TABLE contents DROP COLUMN IF EXISTS failure_code")
