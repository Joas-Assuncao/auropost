from __future__ import annotations

import hashlib
import uuid
from datetime import UTC, datetime, timedelta
from unittest.mock import MagicMock

import pytest

from src.application.errors.application.gone import Gone
from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.usecases.external_link.view_external_link_usecase import (
    ViewExternalLinkInput,
    ViewExternalLinkUseCase,
)


def _token_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def _make_deps(link=None, selected_image=None):
    repo = MagicMock()
    repo.find_by_token_hash.return_value = link
    repo.selected_image_for_content.return_value = selected_image

    uow = MagicMock()
    uow.__enter__ = MagicMock(return_value=MagicMock())
    uow.__exit__ = MagicMock(return_value=False)

    return repo, uow


def _make_link(
    *,
    revoked_at=None,
    expires_days=7,
    content_title="Post Title",
    platform="instagram",
):
    link = MagicMock()
    link.revoked_at = revoked_at
    link.expires_at = datetime.now(UTC) + timedelta(days=expires_days)
    link.client_email = "client@example.com"
    link.client_name = "Client"
    link.last_accessed_at = None

    content = MagicMock(id=uuid.uuid4(), title=content_title, caption="caption")
    scheduled_at = datetime(2026, 8, 1, 10, 0, 0, tzinfo=UTC)
    publication = MagicMock(
        id=uuid.uuid4(),
        platform=platform,
        scheduled_at=scheduled_at,
        content=content,
    )
    link.publication = publication
    return link


class TestViewExternalLinkUseCase:
    def test_returns_content_data_for_valid_token(self):
        # Arrange
        token = "valid-token"
        link = _make_link()
        repo, uow = _make_deps(link=link)
        usecase = ViewExternalLinkUseCase(repo, uow)

        # Act
        result = usecase.execute(ViewExternalLinkInput(token=token))

        # Assert
        assert result["content_title"] == "Post Title"
        assert result["platform"] == "instagram"
        assert result["thumbnail_url"] is None
        assert result["scheduled_at"] is not None
        repo.find_by_token_hash.assert_called_once_with(_token_hash(token))

    def test_returns_thumbnail_url_when_image_selected(self):
        # Arrange
        token = "valid-token"
        link = _make_link()
        image = MagicMock(image_url="https://cdn.example.com/img.jpg")
        repo, uow = _make_deps(link=link, selected_image=image)
        usecase = ViewExternalLinkUseCase(repo, uow)

        # Act
        result = usecase.execute(ViewExternalLinkInput(token=token))

        # Assert
        assert result["thumbnail_url"] == "https://cdn.example.com/img.jpg"

    def test_raises_resource_not_found_when_token_invalid(self):
        # Arrange
        repo, uow = _make_deps(link=None)
        usecase = ViewExternalLinkUseCase(repo, uow)

        # Act & Assert
        with pytest.raises(ResourceNotFound):
            usecase.execute(ViewExternalLinkInput(token="nonexistent"))

    def test_raises_gone_when_link_revoked(self):
        # Arrange
        link = _make_link(revoked_at=datetime.now(UTC))
        repo, uow = _make_deps(link=link)
        usecase = ViewExternalLinkUseCase(repo, uow)

        # Act & Assert
        with pytest.raises(Gone) as exc_info:
            usecase.execute(ViewExternalLinkInput(token="token"))

        assert "already used" in str(exc_info.value)

    def test_raises_gone_when_link_expired(self):
        # Arrange
        link = _make_link(expires_days=-1)
        repo, uow = _make_deps(link=link)
        usecase = ViewExternalLinkUseCase(repo, uow)

        # Act & Assert
        with pytest.raises(Gone) as exc_info:
            usecase.execute(ViewExternalLinkInput(token="token"))

        assert "expired" in str(exc_info.value)

    def test_records_link_accessed_event(self):
        # Arrange
        token = "valid-token"
        link = _make_link()
        session_mock = MagicMock()
        repo, uow = _make_deps(link=link)
        uow.__enter__ = MagicMock(return_value=session_mock)
        usecase = ViewExternalLinkUseCase(repo, uow)

        # Act
        usecase.execute(ViewExternalLinkInput(token=token))

        # Assert — last_accessed_at was set
        assert link.last_accessed_at is not None
        from src.infra.database.models.legacy.content import ApprovalEvent
        added = session_mock.add.call_args[0][0]
        assert isinstance(added, ApprovalEvent)
        assert added.event_type == "link_accessed"
