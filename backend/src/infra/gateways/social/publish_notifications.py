from __future__ import annotations

import logging
import os
import uuid

from src.infra.database.models.legacy.content import ContentPublication
from src.infra.database.models.legacy.user import OrganizationUser, User
from src.infra.database.session import session_scope
from src.infra.gateways.email.sender import send_publication_failed

logger = logging.getLogger(__name__)

_FRONTEND_URL = os.environ.get("FRONTEND_URL", "https://app.auropost.com")


def notify_publication_failed(publication_id: uuid.UUID, reason: str) -> None:
    """Send failure e-mail to workspace owners/managers. Never raises."""
    try:
        with session_scope() as session:
            publication = (
                session.query(ContentPublication)
                .filter(ContentPublication.id == publication_id)
                .first()
            )
            if not publication:
                return

            content = publication.content
            workspace = content.workspace

            schedule_url = (
                f"{_FRONTEND_URL}/workspaces/{workspace.id}/schedules/{publication_id}"
            )

            members = (
                session.query(OrganizationUser)
                .filter(
                    OrganizationUser.organization_id == workspace.organization_id,
                    OrganizationUser.role.in_(["owner", "manager"]),
                )
                .all()
            )

            for member in members:
                user = session.query(User).filter(User.id == member.user_id).first()
                if user and user.email and "@auropost.internal" not in user.email:
                    send_publication_failed(
                        to_email=user.email,
                        workspace_name=workspace.name,
                        content_title=content.title,
                        platform=publication.platform,
                        schedule_url=schedule_url,
                        reason=reason,
                    )
    except Exception:
        logger.exception("failed to send publication-failed notification for %s", publication_id)
