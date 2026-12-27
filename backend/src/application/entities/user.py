"""
User — entity de domínio (pura, sem SQLAlchemy).

Desacoplada da camada de infra. Campos espelham a tabela `users` do banco.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime


@dataclass
class User:
    email: str
    name: str
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    google_id: str | None = None
    cognito_sub: str | None = None
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "email": self.email,
            "name": self.name,
            "created_at": self.created_at.isoformat(),
        }
