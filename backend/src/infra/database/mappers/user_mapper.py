"""
UserMapper — converte entre UserModel (ORM) e User (entity de domínio).

Mantém o domínio completamente desacoplado da camada de persistência.
"""

from __future__ import annotations

from src.application.entities.user import User
from src.infra.database.models.user_model import UserModel


class UserMapper:
    @staticmethod
    def to_entity(model: UserModel) -> User:
        return User(
            id=str(model.id),
            email=model.email,
            name=model.name,
            google_id=model.google_id,
            cognito_sub=model.cognito_sub,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    @staticmethod
    def to_model(entity: User) -> UserModel:
        import uuid as _uuid

        return UserModel(
            id=_uuid.UUID(entity.id) if isinstance(entity.id, str) else entity.id,
            email=entity.email,
            name=entity.name,
            google_id=entity.google_id,
            cognito_sub=entity.cognito_sub,
            created_at=entity.created_at,
        )
