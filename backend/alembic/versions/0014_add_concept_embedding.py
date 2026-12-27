"""contents: add concept_embedding for similar-post detection

Revision ID: 0014
Revises: 0013
Create Date: 2026-05-18

Adiciona concept_embedding vector(1536) em contents para detectar posts
com conceito similar via pgvector cosine distance (OpenAI text-embedding-3-small).

TODO (v2): adicionar image_embedding VECTOR(1024) em content_images para
comparação visual pixel-level (Bedrock Titan Multimodal ou CLIP).
"""
from collections.abc import Sequence

from alembic import op

revision: str = "0014"
down_revision: str | None = "0013"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute(
        "ALTER TABLE contents ADD COLUMN IF NOT EXISTS concept_embedding TEXT"
    )
    op.execute(
        "ALTER TABLE contents ALTER COLUMN concept_embedding TYPE vector(1536) USING NULL"
    )
    op.execute("""
        CREATE INDEX IF NOT EXISTS content_concept_embedding_hnsw
            ON contents USING hnsw (concept_embedding vector_cosine_ops)
            WITH (m = 16, ef_construction = 64)
            WHERE concept_embedding IS NOT NULL
    """)


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS content_concept_embedding_hnsw")
    op.execute("ALTER TABLE contents DROP COLUMN IF EXISTS concept_embedding")
