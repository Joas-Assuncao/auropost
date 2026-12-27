"""RegisterBody — schema Pydantic de validação do body de POST /auth/register."""

from __future__ import annotations

from pydantic import BaseModel, EmailStr


class RegisterBody(BaseModel):
    email: EmailStr
    password: str
    name: str
