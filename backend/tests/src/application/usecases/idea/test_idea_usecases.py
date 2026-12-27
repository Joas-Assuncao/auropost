from __future__ import annotations

import uuid
from datetime import UTC, datetime
from unittest.mock import MagicMock

import pytest

from src.application.errors.application.forbidden import Forbidden
from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.usecases.idea.get_idea_usecase import GetIdeaInput, GetIdeaUseCase
from src.application.usecases.idea.list_ideas_usecase import (
    ListIdeasInput,
    ListIdeasUseCase,
)


def _make_idea(workspace_id=None, idea_id=None):
    idea = MagicMock()
    idea.id = idea_id or uuid.uuid4()
    idea.workspace_id = workspace_id or uuid.uuid4()
    idea.created_by = uuid.uuid4()
    idea.title = "Test Idea"
    idea.description = "Description"
    idea.status = "new"
    idea.priority = "high"
    idea.channel_suggestions = ["instagram"]
    idea.reference_url = None
    idea.reference_files = []
    idea.created_at = datetime(2026, 1, 1, tzinfo=UTC)
    idea.updated_at = datetime(2026, 1, 2, tzinfo=UTC)
    return idea


def _make_deps(idea=None, ideas=None):
    repo = MagicMock()
    repo.find_by_id.return_value = idea
    repo.list_filtered.return_value = ideas or []

    uow = MagicMock()
    session_mock = MagicMock()
    uow.__enter__ = MagicMock(return_value=session_mock)
    uow.__exit__ = MagicMock(return_value=False)
    return repo, uow, session_mock


class TestGetIdeaUseCase:
    def test_returns_idea_dict_for_authorized_user(self):
        # Arrange
        workspace_id = uuid.uuid4()
        idea_id = uuid.uuid4()
        account_id = str(uuid.uuid4())
        idea = _make_idea(workspace_id=workspace_id, idea_id=idea_id)
        repo, uow, session_mock = _make_deps(idea=idea)
        usecase = GetIdeaUseCase(repo, uow)

        with (
            __import__("unittest.mock", fromlist=["patch"]).patch(
                "src.application.usecases.idea.get_idea_usecase.require_user_id",
                return_value=uuid.UUID(account_id),
            ),
            __import__("unittest.mock", fromlist=["patch"]).patch(
                "src.application.usecases.idea.get_idea_usecase.assert_workspace_access",
            ),
        ):
            result = usecase.execute(GetIdeaInput(idea_id=str(idea_id), account_id=account_id))

        assert result["id"] == str(idea_id)
        assert result["title"] == "Test Idea"
        assert result["reference_files"] == []

    def test_raises_resource_not_found_when_idea_missing(self):
        # Arrange
        account_id = str(uuid.uuid4())
        repo, uow, _ = _make_deps(idea=None)
        usecase = GetIdeaUseCase(repo, uow)

        with (
            __import__("unittest.mock", fromlist=["patch"]).patch(
                "src.application.usecases.idea.get_idea_usecase.require_user_id",
                return_value=uuid.UUID(account_id),
            ),
            pytest.raises(ResourceNotFound),
        ):
            usecase.execute(GetIdeaInput(idea_id=str(uuid.uuid4()), account_id=account_id))

    def test_raises_forbidden_when_account_id_missing(self):
        # Arrange
        repo, uow, _ = _make_deps()
        usecase = GetIdeaUseCase(repo, uow)

        with pytest.raises(Forbidden):
            usecase.execute(GetIdeaInput(idea_id=str(uuid.uuid4()), account_id=""))

    def test_includes_reference_files_in_result(self):
        # Arrange
        workspace_id = uuid.uuid4()
        idea_id = uuid.uuid4()
        account_id = str(uuid.uuid4())
        idea = _make_idea(workspace_id=workspace_id, idea_id=idea_id)

        rf = MagicMock()
        rf.id = uuid.uuid4()
        rf.idea_id = idea_id
        rf.file_name = "brief.pdf"
        rf.file_type = "application/pdf"
        rf.file_size = 1024
        rf.s3_key = "files/brief.pdf"
        rf.s3_bucket = "my-bucket"
        rf.created_at = datetime(2026, 1, 1, tzinfo=UTC)
        idea.reference_files = [rf]

        repo, uow, _ = _make_deps(idea=idea)
        usecase = GetIdeaUseCase(repo, uow)

        with (
            __import__("unittest.mock", fromlist=["patch"]).patch(
                "src.application.usecases.idea.get_idea_usecase.require_user_id",
                return_value=uuid.UUID(account_id),
            ),
            __import__("unittest.mock", fromlist=["patch"]).patch(
                "src.application.usecases.idea.get_idea_usecase.assert_workspace_access",
            ),
        ):
            result = usecase.execute(GetIdeaInput(idea_id=str(idea_id), account_id=account_id))

        assert len(result["reference_files"]) == 1
        assert result["reference_files"][0]["file_name"] == "brief.pdf"


class TestListIdeasUseCase:
    def test_returns_empty_list_when_no_ideas(self):
        # Arrange
        workspace_id = uuid.uuid4()
        account_id = str(uuid.uuid4())
        repo, uow, _ = _make_deps(ideas=[])
        usecase = ListIdeasUseCase(repo, uow)

        with (
            __import__("unittest.mock", fromlist=["patch"]).patch(
                "src.application.usecases.idea.list_ideas_usecase.require_user_id",
                return_value=uuid.UUID(account_id),
            ),
            __import__("unittest.mock", fromlist=["patch"]).patch(
                "src.application.usecases.idea.list_ideas_usecase.assert_workspace_access",
            ),
        ):
            result = usecase.execute(
                ListIdeasInput(workspace_id=str(workspace_id), account_id=account_id)
            )

        assert result["ideas"] == []
        assert result["total"] == 0

    def test_returns_list_of_ideas(self):
        # Arrange
        workspace_id = uuid.uuid4()
        account_id = str(uuid.uuid4())
        ideas = [_make_idea(workspace_id=workspace_id) for _ in range(3)]
        repo, uow, _ = _make_deps(ideas=ideas)
        usecase = ListIdeasUseCase(repo, uow)

        with (
            __import__("unittest.mock", fromlist=["patch"]).patch(
                "src.application.usecases.idea.list_ideas_usecase.require_user_id",
                return_value=uuid.UUID(account_id),
            ),
            __import__("unittest.mock", fromlist=["patch"]).patch(
                "src.application.usecases.idea.list_ideas_usecase.assert_workspace_access",
            ),
        ):
            result = usecase.execute(
                ListIdeasInput(workspace_id=str(workspace_id), account_id=account_id)
            )

        assert result["total"] == 3
        assert len(result["ideas"]) == 3

    def test_passes_filters_to_repository(self):
        # Arrange
        workspace_id = uuid.uuid4()
        account_id = str(uuid.uuid4())
        repo, uow, _ = _make_deps(ideas=[])
        usecase = ListIdeasUseCase(repo, uow)

        with (
            __import__("unittest.mock", fromlist=["patch"]).patch(
                "src.application.usecases.idea.list_ideas_usecase.require_user_id",
                return_value=uuid.UUID(account_id),
            ),
            __import__("unittest.mock", fromlist=["patch"]).patch(
                "src.application.usecases.idea.list_ideas_usecase.assert_workspace_access",
            ),
        ):
            usecase.execute(
                ListIdeasInput(
                    workspace_id=str(workspace_id),
                    account_id=account_id,
                    status="new",
                    priority="high",
                    channel="instagram",
                    search="campaign",
                )
            )

        repo.list_filtered.assert_called_once_with(
            uuid.UUID(str(workspace_id)),
            status="new",
            priority="high",
            channel="instagram",
            search="campaign",
        )

    def test_raises_forbidden_when_account_id_missing(self):
        # Arrange
        repo, uow, _ = _make_deps()
        usecase = ListIdeasUseCase(repo, uow)

        with pytest.raises(Forbidden):
            usecase.execute(
                ListIdeasInput(workspace_id=str(uuid.uuid4()), account_id="")
            )
