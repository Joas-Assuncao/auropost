"""LoginBody — schema Pydantic de validação do body de POST /auth/login."""

from __future__ import annotations

from pydantic import BaseModel, EmailStr


class LoginBody(BaseModel):
    email: EmailStr
    password: str
