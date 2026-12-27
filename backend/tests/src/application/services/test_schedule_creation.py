import uuid
from unittest.mock import MagicMock, patch

import pytest

from src.application.services.schedule_creation import (
    ScheduleCreationError,
    create_pending_schedule,
)
from src.infra.database.models.legacy.content import ContentStatus, ContentType


def _make_content(status: str = ContentStatus.draft, content_type: str = ContentType.single) -> MagicMock:
    content = MagicMock()
    content.id = uuid.uuid4()
    content.status = status
    content.content_type = content_type
    return content


def _make_social_account(workspace_id: uuid.UUID, platform: str = "instagram") -> MagicMock:
    sa = MagicMock()
    sa.id = uuid.uuid4()
    sa.workspace_id = workspace_id
    sa.platform = platform
    sa.deleted_at = None
    return sa


class TestCreatePendingSchedule:
    def test_creates_publication_and_promotes_draft_content(self):
        workspace_id = uuid.uuid4()
        content = _make_content()
        social_account = _make_social_account(workspace_id)

        session = MagicMock()
        session.query.return_value.filter.return_value.first.return_value = social_account

        with patch("src.application.services.schedule_creation.ContentPublication") as mock_publication_cls:
            mock_publication_cls.return_value = MagicMock()
            publication = create_pending_schedule(
                session, content, workspace_id, "instagram", "2026-06-01T10:00:00+00:00"
            )

        assert content.status == ContentStatus.approved
        session.add.assert_called_once_with(publication)

    def test_does_not_downgrade_non_draft_content_status(self):
        workspace_id = uuid.uuid4()
        content = _make_content(status=ContentStatus.ready)
        social_account = _make_social_account(workspace_id)

        session = MagicMock()
        session.query.return_value.filter.return_value.first.return_value = social_account

        create_pending_schedule(session, content, workspace_id, "instagram", "2026-06-01T10:00:00+00:00")

        assert content.status == ContentStatus.ready

    def test_raises_when_content_status_not_schedulable(self):
        workspace_id = uuid.uuid4()
        content = _make_content(status="published")
        session = MagicMock()

        with pytest.raises(ScheduleCreationError) as exc_info:
            create_pending_schedule(session, content, workspace_id, "instagram", "2026-06-01T10:00:00+00:00")

        assert exc_info.value.status_code == 409

    def test_raises_when_platform_not_publishable_for_content_type(self):
        workspace_id = uuid.uuid4()
        content = _make_content()
        session = MagicMock()

        with pytest.raises(ScheduleCreationError) as exc_info:
            create_pending_schedule(session, content, workspace_id, "twitter", "2026-06-01T10:00:00+00:00")

        assert exc_info.value.status_code == 422

    def test_raises_when_no_social_account_connected(self):
        workspace_id = uuid.uuid4()
        content = _make_content()

        session = MagicMock()
        session.query.return_value.filter.return_value.first.return_value = None

        with pytest.raises(ScheduleCreationError) as exc_info:
            create_pending_schedule(session, content, workspace_id, "instagram", "2026-06-01T10:00:00+00:00")

        assert exc_info.value.status_code == 422
        assert "instagram" in exc_info.value.detail
