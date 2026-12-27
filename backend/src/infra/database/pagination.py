from __future__ import annotations

import base64
import uuid
from datetime import datetime
from typing import Generic, TypeVar

from pydantic import BaseModel, field_validator
from sqlalchemy.orm import Query

T = TypeVar("T")

_CURSOR_SEP = "|"
_DEFAULT_LIMIT = 50
_MAX_LIMIT = 100


class CursorParams(BaseModel):
    limit: int = _DEFAULT_LIMIT
    cursor: str | None = None

    @field_validator("limit")
    @classmethod
    def clamp_limit(cls, v: int) -> int:
        return max(1, min(v, _MAX_LIMIT))


class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T]
    next_cursor: str | None
    has_more: bool


def encode_cursor(created_at: datetime, record_id: uuid.UUID) -> str:
    raw = f"{created_at.isoformat()}{_CURSOR_SEP}{record_id}"
    return base64.urlsafe_b64encode(raw.encode()).decode()


def decode_cursor(cursor: str) -> tuple[datetime, uuid.UUID]:
    try:
        raw = base64.urlsafe_b64decode(cursor.encode()).decode()
        ts_str, id_str = raw.split(_CURSOR_SEP, 1)
        return datetime.fromisoformat(ts_str), uuid.UUID(id_str)
    except Exception as exc:
        raise ValueError(f"invalid cursor: {cursor}") from exc


def apply_cursor_to_query(
    query: Query,
    model,
    params: CursorParams,
) -> tuple[list, str | None, bool]:
    """Apply cursor pagination to a SQLAlchemy query.

    The query must already have .order_by(model.created_at.desc(), model.id.desc()).
    Returns (items, next_cursor, has_more).
    """
    if params.cursor:
        cursor_dt, cursor_id = decode_cursor(params.cursor)
        query = query.filter(
            (model.created_at < cursor_dt)
            | (
                (model.created_at == cursor_dt) & (model.id < cursor_id)
            )
        )

    rows = query.limit(params.limit + 1).all()
    has_more = len(rows) > params.limit
    items = rows[: params.limit]
    next_cursor = None
    if has_more and items:
        last = items[-1]
        next_cursor = encode_cursor(last.created_at, last.id)
    return items, next_cursor, has_more
