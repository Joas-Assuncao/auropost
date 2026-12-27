"""add carousel fields to contents and content_images

Revision ID: 0025
Revises: 0024
Create Date: 2026-06-28

Adiciona:
- contents.content_type (VARCHAR 20, default 'single') — single | carousel
- contents.slide_count (INTEGER, nullable) — nº de slides quando carrossel
- content_images.slide_index (INTEGER, default 0) — posição no carrossel
- content_images.slide_text (TEXT, nullable) — overlay/headline daquele slide
"""
from __future__ import annotations

from collections.abc import Sequence

from alembic import op

revision: str = "0025"
down_revision: str | None = "0024"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute(
        "ALTER TABLE contents ADD COLUMN IF NOT EXISTS content_type VARCHAR(20) NOT NULL DEFAULT 'single'"
    )
    op.execute("ALTER TABLE contents ADD COLUMN IF NOT EXISTS slide_count INTEGER")
    op.execute(
        "ALTER TABLE content_images ADD COLUMN IF NOT EXISTS slide_index INTEGER NOT NULL DEFAULT 0"
    )
    op.execute("ALTER TABLE content_images ADD COLUMN IF NOT EXISTS slide_text TEXT")


def downgrade() -> None:
    op.execute("ALTER TABLE content_images DROP COLUMN IF EXISTS slide_text")
    op.execute("ALTER TABLE content_images DROP COLUMN IF EXISTS slide_index")
    op.execute("ALTER TABLE contents DROP COLUMN IF EXISTS slide_count")
    op.execute("ALTER TABLE contents DROP COLUMN IF EXISTS content_type")
