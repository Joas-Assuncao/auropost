from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel


class AssignApproversBody(BaseModel):
    user_ids: list[UUID]
