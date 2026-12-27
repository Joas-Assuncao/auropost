"""
Helpers de autorização para usecases. Substituem shared/schedule/authorization
(que depende de FastAPI HTTPException) por erros do domínio do `src/`.
"""

from __future__ import annotations

import uuid

from sqlalchemy.orm import Session

from src.application.errors.application.forbidden import Forbidden
from src.application.errors.application.resource_not_found import ResourceNotFound
from src.infra.database.models.legacy.content import Content, ContentPublication
from src.infra.database.models.legacy.organization import Workspace
from src.infra.database.models.legacy.user import OrganizationUser, User


def require_user_id(account_id: str | None) -> uuid.UUID:
    if not account_id:
        raise Forbidden("account_id missing")
    return uuid.UUID(account_id)


def get_user_org_ids(session: Session, user_id: uuid.UUID) -> list[uuid.UUID]:
    """Retorna as organizações do usuário.

    `user_id` normalmente é o `custom:db_user_id` do token. Tokens sem esse
    claim (ex.: contas Cognito antigas) caem no `sub` do Cognito, que não
    bate com `User.id` — por isso, se a busca direta vier vazia, refazemos
    a resolução por `cognito_sub` (mesmo fallback usado em MeUseCase).
    """
    rows = (
        session.query(OrganizationUser)
        .filter(OrganizationUser.user_id == user_id)
        .all()
    )
    if not rows:
        user = (
            session.query(User)
            .filter(User.cognito_sub == str(user_id))
            .one_or_none()
        )
        if user is not None:
            rows = (
                session.query(OrganizationUser)
                .filter(OrganizationUser.user_id == user.id)
                .all()
            )
    return [m.organization_id for m in rows]


def find_user(session: Session, user_id: uuid.UUID) -> User | None:
    """Resolve o User pelo id do token, com o mesmo fallback por `cognito_sub`."""
    user = session.query(User).filter(User.id == user_id).one_or_none()
    if user is None:
        user = session.query(User).filter(User.cognito_sub == str(user_id)).one_or_none()
    return user


def assert_workspace_access(
    session: Session, workspace_id: uuid.UUID, user_id: uuid.UUID
) -> Workspace:
    workspace = (
        session.query(Workspace)
        .filter(Workspace.id == workspace_id, Workspace.deleted_at.is_(None))
        .first()
    )
    if workspace is None:
        raise ResourceNotFound("workspace not found")
    if workspace.organization_id not in get_user_org_ids(session, user_id):
        raise Forbidden("access denied")
    return workspace


def assert_schedule_access(
    session: Session, schedule_id: uuid.UUID, user_id: uuid.UUID
) -> tuple[ContentPublication, Content, Workspace]:
    publication = (
        session.query(ContentPublication)
        .filter(ContentPublication.id == schedule_id)
        .first()
    )
    if publication is None:
        raise ResourceNotFound("schedule not found")
    content = (
        session.query(Content)
        .filter(Content.id == publication.content_id, Content.deleted_at.is_(None))
        .first()
    )
    if content is None:
        raise ResourceNotFound("content not found")
    workspace = assert_workspace_access(session, content.workspace_id, user_id)
    return publication, content, workspace
