"""
UserRepository — repositório de usuários (PostgreSQL, sync).

Recebe Session via DI. Expõe métodos de domínio:
find_by_id, find_by_email, find_by_cognito_sub, save.
"""

from __future__ import annotations

import uuid as _uuid

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from src.application.contracts.repository import Repository
from src.application.entities.user import User
from src.application.errors.application.email_already_in_use import EmailAlreadyInUse
from src.application.errors.application.resource_not_found import ResourceNotFound
from src.infra.database.mappers.user_mapper import UserMapper
from src.infra.database.models.user_model import UserModel
from src.kernel.di.injectable import injectable


@injectable
class UserRepository(Repository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def find_by_id(self, user_id: str) -> User:
        uid = _uuid.UUID(user_id) if isinstance(user_id, str) else user_id
        model = self.session.get(UserModel, uid)
        if model is None:
            raise ResourceNotFound(f"User {user_id!r} not found")
        return UserMapper.to_entity(model)

    def find_by_email(self, email: str) -> User | None:
        model = (
            self.session.query(UserModel)
            .filter(UserModel.email == email)
            .first()
        )
        return UserMapper.to_entity(model) if model else None

    def find_by_cognito_sub(self, cognito_sub: str) -> User | None:
        model = (
            self.session.query(UserModel)
            .filter(UserModel.cognito_sub == cognito_sub)
            .first()
        )
        return UserMapper.to_entity(model) if model else None

    def save(self, user: User) -> None:
        """Insere ou atualiza (upsert via merge)."""
        model = UserMapper.to_model(user)
        try:
            self.session.merge(model)
        except IntegrityError as exc:
            if "uq_users_email" in str(exc.orig) or "users_email" in str(exc.orig):
                raise EmailAlreadyInUse() from exc
            raise
