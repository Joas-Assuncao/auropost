"""drop password_hash from users

Revision ID: 0027
Revises: 0026
Create Date: 2026-07-09

Remove a coluna `users.password_hash` — vestigial, nunca lida para autenticação
(auth é 100% via Cognito). O único escritor era `sign_up_usecase.py`, código morto
não deployado em produção. Elimina superfície de risco de hash SHA256 sem salt.
"""
from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0027"
down_revision: str | None = "0026"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.drop_column("users", "password_hash")


def downgrade() -> None:
    op.add_column("users", sa.Column("password_hash", sa.Text, nullable=True))
