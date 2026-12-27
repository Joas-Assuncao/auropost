from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import text
from sqlalchemy.orm import Session

_SIMILARITY_THRESHOLD = 0.20
_DEFAULT_TOP_K = 3

# TODO (v2): suportar strategy='visual' usando content_images.image_embedding
# (Bedrock Titan Multimodal ou CLIP) — adicionar coluna vector(1024) e provider dedicado.


@dataclass
class SimilarContent:
    id: uuid.UUID
    title: str
    created_at: datetime
    thumbnail_url: str | None
    distance: float
    content_type: str


def find_similar_contents(
    session: Session,
    workspace_id: uuid.UUID,
    embedding: list[float],
    exclude_id: uuid.UUID,
    top_k: int = _DEFAULT_TOP_K,
    threshold: float = _SIMILARITY_THRESHOLD,
) -> list[SimilarContent]:
    """Retorna até top_k posts do workspace com conceito similar ao embedding fornecido.

    Usa cosine distance via pgvector (<=>). Exclui o próprio post e arquivados.
    Retorna apenas resultados com distance < threshold.
    """
    vector_literal = "[" + ",".join(str(v) for v in embedding) + "]"

    sql = text("""
        SELECT
            c.id,
            c.title,
            c.created_at,
            c.content_type,
            (
                SELECT ci.image_url
                FROM content_images ci
                WHERE ci.content_id = c.id AND ci.selected = true
                LIMIT 1
            ) AS thumbnail_url,
            (c.concept_embedding <=> CAST(:emb AS vector)) AS distance
        FROM contents c
        WHERE
            c.workspace_id = :workspace_id
            AND c.id != :exclude_id
            AND c.status != 'archived'
            AND c.deleted_at IS NULL
            AND c.concept_embedding IS NOT NULL
        ORDER BY distance ASC
        LIMIT :top_k
    """)

    rows = session.execute(
        sql,
        {
            "emb": vector_literal,
            "workspace_id": str(workspace_id),
            "exclude_id": str(exclude_id),
            "top_k": top_k,
        },
    ).fetchall()

    return [
        SimilarContent(
            id=row.id,
            title=row.title,
            created_at=row.created_at,
            thumbnail_url=row.thumbnail_url,
            distance=float(row.distance),
            content_type=row.content_type,
        )
        for row in rows
        if float(row.distance) < threshold
    ]
