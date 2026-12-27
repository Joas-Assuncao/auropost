from __future__ import annotations

import uuid
from unittest.mock import MagicMock, patch

import pytest

from src.application.errors.application.conflict import Conflict
from src.application.errors.application.forbidden import Forbidden
from src.application.errors.http.bad_request import BadRequest
from src.application.usecases.workspace.create_workspace_usecase import (
    CreateWorkspaceInput,
    CreateWorkspaceUseCase,
)

_MOD = "src.application.usecases.workspace.create_workspace_usecase"


def _make_uow():
    uow = MagicMock()
    uow.__enter__ = MagicMock(return_value=MagicMock())
    uow.__exit__ = MagicMock(return_value=False)
    return uow


def _input() -> CreateWorkspaceInput:
    return CreateWorkspaceInput(name="My Brand", industry="fashion", account_id=str(uuid.uuid4()))


class TestCreateWorkspaceUseCase:
    def test_creates_workspace_in_users_single_org(self):
        org_id = uuid.uuid4()
        ws = MagicMock()
        ws.id = uuid.uuid4()
        ws.name = "My Brand"
        ws.industry = "fashion"
        ws.organization_id = org_id
        repo = MagicMock()
        repo.create.return_value = ws
        uow = _make_uow()

        with patch(f"{_MOD}.get_user_org_ids", return_value=[org_id]):
            result = CreateWorkspaceUseCase(repo, uow).execute(_input())

        repo.create.assert_called_once_with(org_id, "My Brand", "fashion")
        assert result.id == ws.id
        assert result.organization_id == org_id
        uow.__exit__.assert_called_once()

    def test_raises_bad_request_when_user_has_no_org(self):
        with patch(f"{_MOD}.get_user_org_ids", return_value=[]), pytest.raises(BadRequest):
            CreateWorkspaceUseCase(MagicMock(), _make_uow()).execute(_input())

    def test_raises_conflict_when_user_has_multiple_orgs(self):
        with patch(f"{_MOD}.get_user_org_ids", return_value=[uuid.uuid4(), uuid.uuid4()]), \
                pytest.raises(Conflict):
            CreateWorkspaceUseCase(MagicMock(), _make_uow()).execute(_input())

    def test_raises_forbidden_when_account_id_missing(self):
        with pytest.raises(Forbidden):
            CreateWorkspaceUseCase(MagicMock(), _make_uow()).execute(
                CreateWorkspaceInput(name="x", industry="y", account_id="")
            )
