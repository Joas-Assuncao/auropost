from __future__ import annotations

import uuid
from datetime import UTC, datetime
from unittest.mock import MagicMock, patch

import pytest

from src.application.errors.application.conflict import Conflict
from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.errors.application.unprocessable import Unprocessable
from src.application.services.schedule_creation import ScheduleCreationError
from src.application.usecases.schedule.create_schedule_usecase import (
    CreateScheduleInput,
    CreateScheduleUseCase,
)
from src.application.usecases.schedule.mutate_schedule_usecases import (
    CancelScheduleUseCase,
    DecideScheduleInput,
    DecideScheduleUseCase,
    ReactivateScheduleUseCase,
    ScheduleActionInput,
    UpdateScheduleInput,
    UpdateScheduleUseCase,
)
from src.application.usecases.schedule.read_schedule_usecases import (
    GetScheduleInput,
    GetScheduleUseCase,
    ListSchedulesInput,
    ListSchedulesUseCase,
)
from src.infra.database.models.legacy.content import ContentStatus, PublicationStatus

_CREATE = "src.application.usecases.schedule.create_schedule_usecase"
_READ = "src.application.usecases.schedule.read_schedule_usecases"
_MUT = "src.application.usecases.schedule.mutate_schedule_usecases"
_ACCOUNT = str(uuid.uuid4())


def _make_uow():
    uow = MagicMock()
    uow.__enter__ = MagicMock(return_value=MagicMock())
    uow.__exit__ = MagicMock(return_value=False)
    return uow


def _publication(status=PublicationStatus.pending_approval, platform="instagram"):
    pub = MagicMock()
    pub.id = uuid.uuid4()
    pub.content_id = uuid.uuid4()
    pub.platform = platform
    pub.scheduled_at = datetime(2026, 3, 1, 12, tzinfo=UTC)
    pub.published_at = None
    pub.status = status
    return pub


def _content(content_type="single", status=ContentStatus.draft, images=None):
    content = MagicMock()
    content.id = uuid.uuid4()
    content.workspace_id = uuid.uuid4()
    content.title = "Post"
    content.caption = "c" * 200
    content.status = status
    content.content_type = content_type
    content.created_by = uuid.uuid4()
    content.images = images if images is not None else []
    return content


def _repo(pub=None):
    repo = MagicMock()
    repo.refresh.side_effect = lambda p: p
    return repo


class TestCreateScheduleUseCase:
    def _run(self, repo, content, create_side_effect=None):
        pub = _publication()
        with patch(f"{_CREATE}.assert_workspace_access"), \
                patch(f"{_CREATE}.create_pending_schedule", side_effect=create_side_effect, return_value=pub) as create:
            repo.find_content_in_workspace.return_value = content
            result = CreateScheduleUseCase(repo, _make_uow()).execute(
                CreateScheduleInput(
                    workspace_id=str(uuid.uuid4()), account_id=_ACCOUNT, content_id=str(uuid.uuid4()),
                    platform="instagram", scheduled_at=datetime(2026, 3, 1, tzinfo=UTC),
                )
            )
        return result, create, pub

    def test_creates_pending_publication(self):
        result, create, pub = self._run(_repo(), _content())

        assert create.call_args.args[3] == "instagram"
        assert result["id"] == str(pub.id)
        assert result["status"] == "pending_approval"

    def test_raises_not_found_when_content_missing(self):
        with pytest.raises(ResourceNotFound):
            self._run(_repo(), None)

    @pytest.mark.parametrize(("code", "error"), [(409, Conflict), (422, Unprocessable)])
    def test_maps_creation_errors(self, code, error):
        with pytest.raises(error):
            self._run(_repo(), _content(), create_side_effect=ScheduleCreationError(code, "nope"))


class TestListSchedulesUseCase:
    def test_serializes_items_with_cover_and_preview(self):
        img = MagicMock(selected=True, image_url="https://img/1.png")
        content = _content(images=[MagicMock(selected=False, image_url="x"), img])
        pub = _publication()
        pub.content = content
        repo = _repo()
        repo.list_for_workspace.return_value = [pub]

        with patch(f"{_READ}.assert_workspace_access"):
            items = ListSchedulesUseCase(repo, _make_uow()).execute(
                ListSchedulesInput(workspace_id=str(uuid.uuid4()), account_id=_ACCOUNT)
            )

        assert len(items) == 1
        item = items[0]
        assert item["caption_preview"] == "c" * 120
        assert item["thumbnail_url"] == "https://img/1.png"
        assert (item["content_type"], item["medium"]) == ("single", "visual")
        assert item["status"] == "pending_approval"

    def test_empty_caption_and_no_images(self):
        content = _content()
        content.caption = ""
        pub = _publication()
        pub.content = content
        repo = _repo()
        repo.list_for_workspace.return_value = [pub]

        with patch(f"{_READ}.assert_workspace_access"):
            items = ListSchedulesUseCase(repo, _make_uow()).execute(
                ListSchedulesInput(workspace_id=str(uuid.uuid4()), account_id=_ACCOUNT)
            )

        assert items[0]["caption_preview"] == ""
        assert items[0]["thumbnail_url"] is None


class TestGetScheduleUseCase:
    def test_returns_textual_medium_for_blog(self):
        content = _content(content_type="blog_article")
        pub = _publication()

        with patch(f"{_READ}.assert_schedule_access", return_value=(pub, content, MagicMock())):
            result = GetScheduleUseCase(_make_uow()).execute(GetScheduleInput(schedule_id=str(pub.id), account_id=_ACCOUNT))

        assert result["medium"] == "textual"
        assert result["workspace_id"] == str(content.workspace_id)
        assert result["content_status"] == "draft"

    def test_propagates_not_found(self):
        with patch(f"{_READ}.assert_schedule_access", side_effect=ResourceNotFound("schedule not found")), \
                pytest.raises(ResourceNotFound):
            GetScheduleUseCase(_make_uow()).execute(GetScheduleInput(schedule_id=str(uuid.uuid4()), account_id=_ACCOUNT))


def _access(pub, content=None, workspace=None):
    return patch(f"{_MUT}.assert_schedule_access", return_value=(pub, content or _content(), workspace or MagicMock()))


def _scheduler_patch(scheduler=None):
    return patch("src.infra.gateways.scheduler.factory.get_scheduler", return_value=scheduler or MagicMock())


class TestUpdateScheduleUseCase:
    def _run(self, pub, scheduler=None, **fields):
        with _access(pub), _scheduler_patch(scheduler):
            return UpdateScheduleUseCase(_repo(), _make_uow()).execute(
                UpdateScheduleInput(schedule_id=str(pub.id), account_id=_ACCOUNT, **fields)
            )

    def test_rejects_empty_update(self):
        with pytest.raises(Unprocessable):
            self._run(_publication())

    def test_recreates_schedule_when_already_scheduled(self):
        pub = _publication(status=PublicationStatus.scheduled)
        scheduler = MagicMock()
        new_at = datetime(2026, 4, 1, tzinfo=UTC)

        result = self._run(pub, scheduler, scheduled_at=new_at)

        assert pub.scheduled_at == new_at
        scheduler.delete_schedule.assert_called_once_with(pub.id)
        scheduler.create_schedule.assert_called_once_with(publication_id=pub.id, platform="instagram", scheduled_at=new_at)
        assert result["scheduled_at"] == new_at.isoformat()

    def test_does_not_touch_scheduler_when_pending(self):
        scheduler = MagicMock()

        self._run(_publication(), scheduler, platform="linkedin")

        scheduler.create_schedule.assert_not_called()

    def test_rejects_status_that_blocks_edit(self):
        with pytest.raises(Conflict):
            self._run(_publication(status=PublicationStatus.published), scheduled_at=datetime.now(UTC))

    def test_rejects_platform_incompatible_with_content_type(self):
        pub = _publication()
        with _access(pub, _content(content_type="blog_article")), _scheduler_patch(), pytest.raises(Unprocessable):
            UpdateScheduleUseCase(_repo(), _make_uow()).execute(
                UpdateScheduleInput(schedule_id=str(pub.id), account_id=_ACCOUNT, platform="instagram")
            )


class TestCancelAndReactivate:
    def test_cancel_sets_canceled(self):
        pub = _publication(status=PublicationStatus.scheduled)
        with _access(pub):
            result = CancelScheduleUseCase(_repo(), _make_uow()).execute(ScheduleActionInput(str(pub.id), _ACCOUNT))

        assert pub.status == PublicationStatus.canceled
        assert result == {"id": str(pub.id), "status": "canceled"}

    @pytest.mark.parametrize("status", [PublicationStatus.published, PublicationStatus.canceled])
    def test_cancel_rejects_non_cancelable(self, status):
        with _access(_publication(status=status)), pytest.raises(Conflict):
            CancelScheduleUseCase(_repo(), _make_uow()).execute(ScheduleActionInput(str(uuid.uuid4()), _ACCOUNT))

    @pytest.mark.parametrize("status", [PublicationStatus.canceled, PublicationStatus.failed])
    def test_reactivate_recreates_schedule(self, status):
        pub = _publication(status=status)
        scheduler = MagicMock()
        with _access(pub), _scheduler_patch(scheduler):
            result = ReactivateScheduleUseCase(_repo(), _make_uow()).execute(ScheduleActionInput(str(pub.id), _ACCOUNT))

        assert pub.status == PublicationStatus.scheduled
        scheduler.create_schedule.assert_called_once()
        assert result["status"] == "scheduled"

    def test_reactivate_rejects_other_statuses(self):
        with _access(_publication(status=PublicationStatus.scheduled)), _scheduler_patch(), pytest.raises(Conflict):
            ReactivateScheduleUseCase(_repo(), _make_uow()).execute(ScheduleActionInput(str(uuid.uuid4()), _ACCOUNT))


class TestDecideScheduleUseCase:
    def _run(self, pub, decision, content=None, creator=None, allowed=(True, None), scheduler=None, send=None):
        repo = _repo()
        repo.find_user.return_value = creator
        scheduler = scheduler or MagicMock()
        send = send or MagicMock()
        with _access(pub, content), _scheduler_patch(scheduler), \
                patch(f"{_MUT}.can_approve", return_value=allowed), \
                patch("src.infra.gateways.email.sender.send_approval_decided", send):
            result = DecideScheduleUseCase(repo, _make_uow()).execute(
                DecideScheduleInput(schedule_id=str(pub.id), account_id=_ACCOUNT, decision=decision)
            )
        return result, repo, scheduler, send

    def test_approve_schedules_and_notifies_creator(self):
        pub = _publication()
        content = _content()
        creator = MagicMock(email="c@x.com")
        creator.name = "Cri"
        creator.id = content.created_by

        result, repo, scheduler, send = self._run(pub, "approved", content, creator)

        assert pub.status == PublicationStatus.scheduled
        assert content.status == ContentStatus.approved
        scheduler.create_schedule.assert_called_once()
        scheduler.delete_reminders.assert_called_once_with(pub.id)
        assert repo.add_event.call_args.args[0].event_type == "approved"
        send.assert_called_once()
        assert send.call_args.args[3] == "approved"
        assert result["status"] == "scheduled"

    def test_reject_cancels_and_deletes_schedule(self):
        pub = _publication()
        scheduler = MagicMock()

        result, repo, scheduler, _send = self._run(pub, "rejected", scheduler=scheduler)

        assert pub.status == PublicationStatus.canceled
        scheduler.delete_schedule.assert_called_once_with(pub.id)
        assert repo.add_event.call_args.args[0].event_type == "rejected"
        assert result["status"] == "canceled"

    def test_ready_content_keeps_status_on_approve(self):
        content = _content(status=ContentStatus.ready)

        self._run(_publication(), "approved", content)

        assert content.status == ContentStatus.ready

    def test_no_email_when_creator_is_the_approver(self):
        content = _content()
        content.created_by = uuid.UUID(_ACCOUNT)
        creator = MagicMock(email="me@x.com")
        creator.id = uuid.UUID(_ACCOUNT)
        send = MagicMock()

        self._run(_publication(), "approved", content, creator, send=send)

        send.assert_not_called()

    def test_rejects_when_not_pending(self):
        with pytest.raises(Conflict):
            self._run(_publication(status=PublicationStatus.scheduled), "approved")

    def test_rejects_when_not_allowed_to_approve(self):
        with pytest.raises(Conflict, match="designate"):
            self._run(_publication(), "approved", allowed=(False, "designate an approver before approving your own content"))
