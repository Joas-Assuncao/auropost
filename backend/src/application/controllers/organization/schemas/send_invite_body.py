from __future__ import annotations

from pydantic import BaseModel, EmailStr


class SendInviteBody(BaseModel):
    email: EmailStr
