"""Regras de elegibilidade de aprovadores (owner/manager/reviewer)."""

from __future__ import annotations

import uuid

from sqlalchemy.orm import Session

from src.infra.database.models.legacy.content import ContentApprover, ContentPublication
from src.infra.database.models.legacy.organization import Workspace
from src.infra.database.models.legacy.user import OrganizationRole, OrganizationUser

APPROVER_ROLES = {OrganizationRole.owner, OrganizationRole.manager, OrganizationRole.reviewer}


def count_eligible_approvers(session: Session, workspace: Workspace) -> int:
    return (
        session.query(OrganizationUser)
        .filter(
            OrganizationUser.organization_id == workspace.organization_id,
            OrganizationUser.role.in_([r.value for r in APPROVER_ROLES]),
        )
        .count()
    )


def has_designated_approvers(session: Session, publication_id: uuid.UUID) -> bool:
    return (
        session.query(ContentApprover)
        .filter(ContentApprover.publication_id == publication_id)
        .count()
        > 0
    )


def is_designated_approver(session: Session, publication_id: uuid.UUID, user_id: uuid.UUID) -> bool:
    return (
        session.query(ContentApprover)
        .filter(ContentApprover.publication_id == publication_id, ContentApprover.user_id == user_id)
        .first()
        is not None
    )


def get_user_role_in_workspace(
    session: Session, workspace: Workspace, user_id: uuid.UUID
) -> OrganizationRole | None:
    membership = (
        session.query(OrganizationUser)
        .filter(
            OrganizationUser.organization_id == workspace.organization_id,
            OrganizationUser.user_id == user_id,
        )
        .first()
    )
    if membership is None:
        return None
    return OrganizationRole(membership.role)


def can_approve(
    session: Session,
    publication: ContentPublication,
    workspace: Workspace,
    user_id: uuid.UUID,
    content_created_by: uuid.UUID,
) -> tuple[bool, str | None]:
    """(allowed, error_message).

    - Com aprovadores designados: o usuário precisa estar na lista.
    - Sem designados: 1 elegível na org → qualquer elegível aprova (inclusive o autor);
      2+ elegíveis → autor não pode aprovar o próprio conteúdo sem designar.
    """
    role = get_user_role_in_workspace(session, workspace, user_id)
    if role not in APPROVER_ROLES:
        return False, "you do not have permission to approve"

    if has_designated_approvers(session, publication.id):
        if not is_designated_approver(session, publication.id, user_id):
            return False, "you are not a designated approver for this schedule"
        return True, None

    eligible_count = count_eligible_approvers(session, workspace)
    if eligible_count > 1 and user_id == content_created_by:
        return False, "designate an approver before approving your own content"

    return True, None
