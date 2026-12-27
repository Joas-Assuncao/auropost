from __future__ import annotations

import uuid
from datetime import UTC, datetime
from unittest.mock import MagicMock, patch

import pytest

from src.application.errors.application.forbidden import Forbidden
from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.errors.http.bad_request import BadRequest
from src.application.usecases.idea.create_idea_usecase import (
    CreateIdeaInput,
    CreateIdeaUseCase,
)
from src.application.usecases.idea.create_reference_upload_url_usecase import (
    CreateReferenceUploadUrlInput,
    CreateReferenceUploadUrlUseCase,
)
from src.application.usecases.idea.delete_idea_usecase import (
    DeleteIdeaInput,
    DeleteIdeaUseCase,
)
from src.application.usecases.idea.update_idea_status_usecase import (
    UpdateIdeaStatusInput,
    UpdateIdeaStatusUseCase,
)
from src.application.usecases.idea.update_idea_usecase import (
    UpdateIdeaInput,
    UpdateIdeaUseCase,
)

_PKG = "src.application.usecases.idea"


def _make_uow():
    uow = MagicMock()
    uow.__enter__ = MagicMock(return_value=MagicMock())
    uow.__exit__ = MagicMock(return_value=False)
    return uow


def _idea(status: str = "suggested"):
    idea = MagicMock()
    idea.id = uuid.uuid4()
    idea.workspace_id = uuid.uuid4()
    idea.created_by = uuid.uuid4()
    idea.title = "T"
    idea.description = "D"
    idea.status = status
    idea.priority = "medium"
    idea.channel_suggestions = ["instagram"]
    idea.reference_url = None
    idea.created_at = datetime(2026, 1, 1, tzinfo=UTC)
    idea.updated_at = datetime(2026, 1, 2, tzinfo=UTC)
    idea.reference_files = []
    return idea


_ACCOUNT = str(uuid.uuid4())


class TestCreateIdeaUseCase:
    def test_persists_suggested_idea_and_returns_contract(self):
        ws_id = uuid.uuid4()
        repo = MagicMock()
        repo.add.side_effect = lambda idea: idea
        for attr in ("created_at", "updated_at"):
            pass

        with patch(f"{_PKG}.create_idea_usecase.assert_workspace_access"):
            result = CreateIdeaUseCase(repo, _make_uow()).execute(
                CreateIdeaInput(
                    workspace_id=str(ws_id),
                    account_id=_ACCOUNT,
                    title="Reels",
                    description="Bastidores",
                    priority="high",
                    channel_suggestions=["instagram"],
                )
            )

        idea = repo.add.call_args.args[0]
        assert (idea.workspace_id, idea.title, idea.status, idea.priority) == (ws_id, "Reels", "suggested", "high")
        assert idea.created_by == uuid.UUID(_ACCOUNT)
        assert result["status"] == "suggested"
        assert result["reference_files"] == []

    def test_raises_forbidden_without_account(self):
        with pytest.raises(Forbidden):
            CreateIdeaUseCase(MagicMock(), _make_uow()).execute(
                CreateIdeaInput(workspace_id=str(uuid.uuid4()), account_id="", title="t", description="d", priority="low")
            )


class TestUpdateIdeaUseCase:
    def test_applies_only_non_null_changes(self):
        idea = _idea()
        repo = MagicMock()
        repo.find_by_id.return_value = idea
        repo.refresh.side_effect = lambda i: i

        with patch(f"{_PKG}.update_idea_usecase.assert_workspace_access"):
            result = UpdateIdeaUseCase(repo, _make_uow()).execute(
                UpdateIdeaInput(
                    idea_id=str(idea.id), account_id=_ACCOUNT, changes={"title": "Novo", "priority": "urgent"}
                )
            )

        assert idea.title == "Novo"
        assert idea.priority == "urgent"
        assert idea.description == "D"
        assert result["id"] == str(idea.id)

    def test_raises_not_found(self):
        repo = MagicMock()
        repo.find_by_id.return_value = None

        with pytest.raises(ResourceNotFound):
            UpdateIdeaUseCase(repo, _make_uow()).execute(
                UpdateIdeaInput(idea_id=str(uuid.uuid4()), account_id=_ACCOUNT, changes={})
            )


class TestUpdateIdeaStatusUseCase:
    def _run(self, idea, new_status):
        repo = MagicMock()
        repo.find_by_id.return_value = idea
        repo.refresh.side_effect = lambda i: i
        with patch(f"{_PKG}.update_idea_status_usecase.assert_workspace_access"):
            return UpdateIdeaStatusUseCase(repo, _make_uow()).execute(
                UpdateIdeaStatusInput(idea_id=str(idea.id), account_id=_ACCOUNT, status=new_status)
            )

    @pytest.mark.parametrize(("current", "target"), [("suggested", "approved"), ("approved", "in_calendar"), ("rejected", "suggested")])
    def test_allows_valid_transition(self, current, target):
        idea = _idea(status=current)

        result = self._run(idea, target)

        assert idea.status == target
        assert result["status"] == target

    @pytest.mark.parametrize(("current", "target"), [("suggested", "in_calendar"), ("in_calendar", "suggested"), ("archived", "approved")])
    def test_rejects_invalid_transition(self, current, target):
        with pytest.raises(BadRequest, match="invalid status transition"):
            self._run(_idea(status=current), target)


class TestDeleteIdeaUseCase:
    def test_deletes_idea_and_reference_objects(self, monkeypatch):
        idea = _idea()
        rf = MagicMock(s3_key="ws/idea/f1")
        repo = MagicMock()
        repo.find_by_id.return_value = idea
        repo.list_reference_files.return_value = [rf]

        with patch(f"{_PKG}.delete_idea_usecase.assert_workspace_access"), \
                patch("src.infra.gateways.storage.s3_object_store.delete_objects") as delete_objects, \
                patch(f"{_PKG}.delete_idea_usecase.IDEA_REFERENCES_BUCKET", "bucket-x"):
            DeleteIdeaUseCase(repo, _make_uow()).execute(DeleteIdeaInput(idea_id=str(idea.id), account_id=_ACCOUNT))

        delete_objects.assert_called_once_with("bucket-x", ["ws/idea/f1"])
        repo.delete.assert_called_once_with(idea)

    def test_skips_s3_when_no_reference_files(self):
        idea = _idea()
        repo = MagicMock()
        repo.find_by_id.return_value = idea
        repo.list_reference_files.return_value = []

        with patch(f"{_PKG}.delete_idea_usecase.assert_workspace_access"), \
                patch("src.infra.gateways.storage.s3_object_store.delete_objects") as delete_objects:
            DeleteIdeaUseCase(repo, _make_uow()).execute(DeleteIdeaInput(idea_id=str(idea.id), account_id=_ACCOUNT))

        delete_objects.assert_not_called()
        repo.delete.assert_called_once_with(idea)


class TestCreateReferenceUploadUrlUseCase:
    def _input(self, idea_id, **overrides):
        base = dict(idea_id=str(idea_id), account_id=_ACCOUNT, file_name="my file.png", file_type="image/png", file_size=1024)
        base.update(overrides)
        return CreateReferenceUploadUrlInput(**base)

    def test_registers_file_and_returns_presigned_url(self):
        idea = _idea()
        repo = MagicMock()
        repo.find_by_id.return_value = idea
        repo.count_reference_files.return_value = 0

        with patch(f"{_PKG}.create_reference_upload_url_usecase.assert_workspace_access"), \
                patch(f"{_PKG}.create_reference_upload_url_usecase.IDEA_REFERENCES_BUCKET", "bucket-x"), \
                patch("src.infra.gateways.storage.s3_object_store.generate_presigned_put_url", return_value="https://put") as presign:
            result = CreateReferenceUploadUrlUseCase(repo, _make_uow()).execute(self._input(idea.id))

        rf = repo.add_reference_file.call_args.args[0]
        assert rf.s3_key == f"{idea.workspace_id}/{idea.id}/{rf.id}/my_file.png"
        assert rf.s3_bucket == "bucket-x"
        presign.assert_called_once_with("bucket-x", rf.s3_key, "image/png", 300)
        assert result.upload_url == "https://put"
        assert result.file_id == rf.id
        assert result.expires_in == 300

    def test_rejects_disallowed_type(self):
        with pytest.raises(BadRequest, match="file_type"):
            CreateReferenceUploadUrlUseCase(MagicMock(), _make_uow()).execute(
                self._input(uuid.uuid4(), file_type="text/plain")
            )

    def test_rejects_oversized_file(self):
        with pytest.raises(BadRequest, match="10 MB"):
            CreateReferenceUploadUrlUseCase(MagicMock(), _make_uow()).execute(
                self._input(uuid.uuid4(), file_size=10_485_761)
            )

    def test_rejects_when_idea_is_full(self):
        idea = _idea()
        repo = MagicMock()
        repo.find_by_id.return_value = idea
        repo.count_reference_files.return_value = 5

        with patch(f"{_PKG}.create_reference_upload_url_usecase.assert_workspace_access"), \
                pytest.raises(BadRequest, match="maximum of 5"):
            CreateReferenceUploadUrlUseCase(repo, _make_uow()).execute(self._input(idea.id))
