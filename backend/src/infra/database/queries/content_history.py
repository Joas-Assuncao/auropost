from __future__ import annotations

import uuid

from sqlalchemy import text
from sqlalchemy.orm import Session

_DEFAULT_LIMIT = 5


def get_recent_brand_history(
    session: Session,
    workspace_id: uuid.UUID,
    limit: int = _DEFAULT_LIMIT,
) -> list[dict]:
    """Returns the most recent non-archived posts for a workspace.

    Each dict contains: concept, visual_format, created_at.
    Used to inject brand history into content generation prompts to prevent
    concept and visual-format repetition.
    """
    sql = text("""
        SELECT concept, visual_format, created_at
        FROM contents
        WHERE
            workspace_id = :workspace_id
            AND status != 'archived'
            AND deleted_at IS NULL
            AND concept IS NOT NULL
        ORDER BY created_at DESC
        LIMIT :limit
    """)

    rows = session.execute(
        sql,
        {"workspace_id": str(workspace_id), "limit": limit},
    ).fetchall()

    return [
        {
            "concept": row.concept,
            "visual_format": row.visual_format or "editorial_photo",
            "created_at": row.created_at,
        }
        for row in rows
    ]
