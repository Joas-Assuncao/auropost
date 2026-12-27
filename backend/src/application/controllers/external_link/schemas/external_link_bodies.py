from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, EmailStr, Field


class CreateExternalLinkBody(BaseModel):
    expires_in_days: int = Field(default=7, ge=1, le=90)
    client_email: EmailStr | None = None
    client_name: str | None = None


class DecideExternalLinkBody(BaseModel):
    decision: Literal["approve", "reject"]
    name: str = Field(min_length=1)
    email: EmailStr
    note: str | None = None
