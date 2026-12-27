from __future__ import annotations

import uuid
from unittest.mock import MagicMock, patch

import pytest

from src.application.errors.application.forbidden import Forbidden
from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.usecases.workspace.update_workspace_usecase import (
    UpdateWorkspaceInput,
    UpdateWorkspaceUseCase,
)
from src.infra.gateways.jobs.base import WorkerKey

_MOD = "src.application.usecases.workspace.update_workspace_usecase"


def _make_uow():
    uow = MagicMock()
    uow.__enter__ = MagicMock(return_value=MagicMock())
    uow.__exit__ = MagicMock(return_value=False)
    return uow


def _workspace(logo_url: str | None = None):
    ws = MagicMock()
    ws.id = uuid.uuid4()
    ws.name = "Old"
    ws.industry = "fashion"
    ws.organization_id = uuid.uuid4()
    ws.logo_url = logo_url
    ws.onboarding_profile = None
    return ws


def _run(repo, ws, changes, dispatcher=None):
    dispatcher = dispatcher or MagicMock()
    with patch(f"{_MOD}.assert_workspace_access", return_value=ws), \
            patch("src.infra.gateways.jobs.factory.get_worker_dispatcher", return_value=dispatcher):
        return UpdateWorkspaceUseCase(repo, _make_uow()).execute(
            UpdateWorkspaceInput(workspace_id=str(ws.id), account_id=str(uuid.uuid4()), changes=changes)
        )


class TestUpdateWorkspaceUseCase:
    def test_updates_workspace_fields_only(self):
        ws = _workspace()
        repo = MagicMock()

        result = _run(repo, ws, {"name": "New", "industry": "tech"})

        assert ws.name == "New"
        assert ws.industry == "tech"
        repo.ensure_onboarding_profile.assert_not_called()
        assert result.id == ws.id

    def test_writes_onboarding_fields_into_profile(self):
        ws = _workspace()
        profile = MagicMock()
        repo = MagicMock()
        repo.ensure_onboarding_profile.return_value = profile

        _run(repo, ws, {"positioning": "Premium", "voice_tones": ["bold"]})

        repo.ensure_onboarding_profile.assert_called_once_with(ws)
        assert profile.positioning == "Premium"
        assert profile.voice_tones == ["bold"]
        assert ws.name == "Old"

    def test_logo_change_marks_processing_and_dispatches_worker_after_commit(self):
        ws = _workspace(logo_url="https://cdn/old.png")
        profile = MagicMock()
        repo = MagicMock()
        repo.ensure_onboarding_profile.return_value = profile
        dispatcher = MagicMock()

        _run(repo, ws, {"logo_url": "https://cdn/new.png"}, dispatcher)

        assert ws.logo_url == "https://cdn/new.png"
        assert profile.logo_status == "processing"
        dispatcher.dispatch.assert_called_once_with(
            WorkerKey.logo_describe, {"workspace_id": str(ws.id), "logo_url": "https://cdn/new.png"}
        )

    def test_same_logo_does_not_dispatch(self):
        ws = _workspace(logo_url="https://cdn/same.png")
        dispatcher = MagicMock()

        _run(MagicMock(), ws, {"logo_url": "https://cdn/same.png"}, dispatcher)

        dispatcher.dispatch.assert_not_called()

    def test_propagates_not_found_from_authorization(self):
        with patch(f"{_MOD}.assert_workspace_access", side_effect=ResourceNotFound("workspace not found")), \
                pytest.raises(ResourceNotFound):
            UpdateWorkspaceUseCase(MagicMock(), _make_uow()).execute(
                UpdateWorkspaceInput(workspace_id=str(uuid.uuid4()), account_id=str(uuid.uuid4()), changes={})
            )

    def test_raises_forbidden_when_account_id_missing(self):
        with pytest.raises(Forbidden):
            UpdateWorkspaceUseCase(MagicMock(), _make_uow()).execute(
                UpdateWorkspaceInput(workspace_id=str(uuid.uuid4()), account_id="", changes={})
            )
