from __future__ import annotations

import uuid
from datetime import UTC, datetime
from unittest.mock import MagicMock, patch

import pytest

from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.usecases.user.delete_user_data_usecase import (
    DeleteUserDataInput,
    DeleteUserDataUseCase,
)
from src.application.usecases.user.export_user_data_usecase import (
    ExportUserDataInput,
    ExportUserDataUseCase,
)

_EXPORT = "src.application.usecases.user.export_user_data_usecase"
_DELETE = "src.application.usecases.user.delete_user_data_usecase"


def _make_uow():
    uow = MagicMock()
    uow.__enter__ = MagicMock(return_value=MagicMock())
    uow.__exit__ = MagicMock(return_value=False)
    return uow


def _workspace():
    ws = MagicMock()
    ws.id = uuid.uuid4()
    ws.name = "Brand"
    ws.industry = "fashion"
    ws.timezone = "UTC"
    ws.logo_url = None
    ws.site_url = None
    ws.instagram_url = None
    ws.onboarding_step = 3
    ws.created_at = datetime(2026, 1, 1, tzinfo=UTC)
    return ws


class TestExportUserDataUseCase:
    def test_builds_full_export_payload(self):
        org_id = uuid.uuid4()
        ws = _workspace()
        workspaces = MagicMock()
        workspaces.first_for_organization.return_value = ws
        profile = MagicMock(voice_tones=["bold"], color_palette=["#000"], visual_style="min",
                            approved_vocabulary=[], forbidden_terms=[], positioning="P")
        persona = MagicMock(description="d", age_range="18-24", preferred_channels=["ig"], pain_points=["x"])
        persona.id = uuid.uuid4()
        persona.name = "Ana"
        channel = MagicMock(platform="instagram")
        demo = MagicMock(content_type="feed", body="b", status="draft")
        demo.id = uuid.uuid4()
        data = MagicMock()
        data.profile_for_workspace.return_value = profile
        data.personas_for_workspace.return_value = [persona]
        data.active_channels_for_workspace.return_value = [channel]
        data.demo_contents_for_workspace.return_value = [demo]
        account_id = str(uuid.uuid4())

        with patch(f"{_EXPORT}.get_user_org_ids", return_value=[org_id]):
            result = ExportUserDataUseCase(workspaces, data, _make_uow()).execute(
                ExportUserDataInput(account_id=account_id)
            )

        workspaces.first_for_organization.assert_called_once_with(org_id)
        assert result["user_id"] == account_id
        assert result["workspace"]["id"] == str(ws.id)
        assert result["workspace"]["created_at"] == "2026-01-01T00:00:00+00:00"
        assert result["brand_profile"]["positioning"] == "P"
        assert result["personas"] == [
            {
                "id": str(persona.id),
                "name": "Ana",
                "description": "d",
                "age_range": "18-24",
                "preferred_channels": ["ig"],
                "pain_points": ["x"],
            }
        ]
        assert result["connected_channels"] == ["instagram"]
        assert result["demo_content"] == [{"id": str(demo.id), "content_type": "feed", "body": "b", "status": "draft"}]

    def test_brand_profile_is_null_without_profile(self):
        workspaces = MagicMock()
        workspaces.first_for_organization.return_value = _workspace()
        data = MagicMock()
        data.profile_for_workspace.return_value = None
        data.personas_for_workspace.return_value = []
        data.active_channels_for_workspace.return_value = []
        data.demo_contents_for_workspace.return_value = []

        with patch(f"{_EXPORT}.get_user_org_ids", return_value=[uuid.uuid4()]):
            result = ExportUserDataUseCase(workspaces, data, _make_uow()).execute(
                ExportUserDataInput(account_id=str(uuid.uuid4()))
            )

        assert result["brand_profile"] is None
        assert result["personas"] == []

    def test_raises_not_found_without_org(self):
        with patch(f"{_EXPORT}.get_user_org_ids", return_value=[]), pytest.raises(ResourceNotFound):
            ExportUserDataUseCase(MagicMock(), MagicMock(), _make_uow()).execute(
                ExportUserDataInput(account_id=str(uuid.uuid4()))
            )

    def test_raises_not_found_without_workspace(self):
        workspaces = MagicMock()
        workspaces.first_for_organization.return_value = None

        with patch(f"{_EXPORT}.get_user_org_ids", return_value=[uuid.uuid4()]), pytest.raises(ResourceNotFound):
            ExportUserDataUseCase(workspaces, MagicMock(), _make_uow()).execute(
                ExportUserDataInput(account_id=str(uuid.uuid4()))
            )


class TestDeleteUserDataUseCase:
    def test_soft_deletes_workspace_and_returns_timestamp(self):
        ws = _workspace()
        workspaces = MagicMock()
        workspaces.first_for_organization.return_value = ws
        data = MagicMock()
        uow = _make_uow()

        with patch(f"{_DELETE}.get_user_org_ids", return_value=[uuid.uuid4()]):
            deleted_at = DeleteUserDataUseCase(workspaces, data, uow).execute(
                DeleteUserDataInput(account_id=str(uuid.uuid4()))
            )

        data.soft_delete_workspace.assert_called_once_with(ws, deleted_at)
        assert deleted_at.tzinfo is not None
        uow.__exit__.assert_called_once()

    def test_succeeds_without_workspace(self):
        workspaces = MagicMock()
        workspaces.first_for_organization.return_value = None
        data = MagicMock()

        with patch(f"{_DELETE}.get_user_org_ids", return_value=[uuid.uuid4()]):
            DeleteUserDataUseCase(workspaces, data, _make_uow()).execute(
                DeleteUserDataInput(account_id=str(uuid.uuid4()))
            )

        data.soft_delete_workspace.assert_not_called()

    def test_raises_not_found_without_org(self):
        with patch(f"{_DELETE}.get_user_org_ids", return_value=[]), pytest.raises(ResourceNotFound):
            DeleteUserDataUseCase(MagicMock(), MagicMock(), _make_uow()).execute(
                DeleteUserDataInput(account_id=str(uuid.uuid4()))
            )
