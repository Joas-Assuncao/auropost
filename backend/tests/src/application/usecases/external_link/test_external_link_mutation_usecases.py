from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from unittest.mock import MagicMock, patch

import pytest

from src.application.errors.application.conflict import Conflict
from src.application.errors.application.gone import Gone
from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.usecases.external_link.create_external_link_usecase import (
    CreateExternalLinkInput,
    CreateExternalLinkUseCase,
)
from src.application.usecases.external_link.decide_external_link_usecase import (
    DecideExternalLinkInput,
    DecideExternalLinkUseCase,
)
from src.application.usecases.external_link.revoke_external_link_usecase import (
    RevokeExternalLinkInput,
    RevokeExternalLinkUseCase,
)
from src.infra.database.models.legacy.content import ContentStatus, PublicationStatus

_PKG = "src.application.usecases.external_link"


def _make_uow():
    uow = MagicMock()
    uow.__enter__ = MagicMock(return_value=MagicMock())
    uow.__exit__ = MagicMock(return_value=False)
    return uow


def _schedule():
    publication = MagicMock()
    publication.id = uuid.uuid4()
    content = MagicMock()
    content.title = "Post"
    return publication, content, MagicMock()


class TestCreateExternalLinkUseCase:
    def _run(self, repo, client_email, send):
        with patch(f"{_PKG}.create_external_link_usecase.assert_schedule_access", return_value=_schedule()), \
                patch("src.infra.gateways.email.sender.send_external_link", send):
            return CreateExternalLinkUseCase(repo, _make_uow()).execute(
                CreateExternalLinkInput(
                    schedule_id=str(uuid.uuid4()),
                    account_id=str(uuid.uuid4()),
                    expires_in_days=3,
                    client_email=client_email,
                    client_name="Cliente",
                )
            )

    def test_creates_link_event_and_emails_client(self):
        repo = MagicMock()
        repo.add.side_effect = lambda link: setattr(link, "id", uuid.uuid4()) or link
        send = MagicMock()

        result = self._run(repo, "c@x.com", send)

        link = repo.add.call_args.args[0]
        assert link.client_email == "c@x.com"
        assert repo.add_event.call_args.args[0].event_type == "link_created"
        assert result.portal_url.startswith("http://localhost:5173/external/approval/")
        assert result.id == link.id
        assert (result.expires_at - datetime.now(UTC)) < timedelta(days=3, minutes=1)
        send.assert_called_once()
        assert send.call_args.args[0] == "c@x.com"
        assert send.call_args.args[3] == result.portal_url

    def test_does_not_email_without_client_email(self):
        repo = MagicMock()
        repo.add.side_effect = lambda link: setattr(link, "id", uuid.uuid4()) or link
        send = MagicMock()

        result = self._run(repo, None, send)

        send.assert_not_called()
        assert result.client_email is None


class TestRevokeExternalLinkUseCase:
    def _run(self, repo):
        with patch(f"{_PKG}.revoke_external_link_usecase.assert_schedule_access", return_value=_schedule()):
            RevokeExternalLinkUseCase(repo, _make_uow()).execute(
                RevokeExternalLinkInput(schedule_id=str(uuid.uuid4()), link_id=str(uuid.uuid4()), account_id=str(uuid.uuid4()))
            )

    def test_sets_revoked_at(self):
        link = MagicMock(revoked_at=None)
        repo = MagicMock()
        repo.find_by_id_for_publication.return_value = link

        self._run(repo)

        assert link.revoked_at is not None

    def test_raises_not_found(self):
        repo = MagicMock()
        repo.find_by_id_for_publication.return_value = None

        with pytest.raises(ResourceNotFound):
            self._run(repo)


def _link(**overrides):
    link = MagicMock()
    link.revoked_at = None
    link.expires_at = datetime.now(UTC) + timedelta(days=1)
    link.created_by = uuid.uuid4()
    link.publication = MagicMock()
    link.publication.id = uuid.uuid4()
    link.publication.status = PublicationStatus.pending_approval
    link.publication.platform = "instagram"
    link.publication.scheduled_at = datetime.now(UTC) + timedelta(days=2)
    link.publication.content = MagicMock()
    link.publication.content.status = ContentStatus.draft
    link.publication.content.title = "Post"
    link.publication.content.workspace_id = uuid.uuid4()
    for k, v in overrides.items():
        setattr(link, k, v)
    return link


class TestDecideExternalLinkUseCase:
    def _run(self, link, decision="approve", creator=None, scheduler=None, send=None):
        repo = MagicMock()
        repo.find_by_token_hash.return_value = link
        repo.find_user.return_value = creator
        scheduler = scheduler or MagicMock()
        send = send or MagicMock()
        with patch("src.infra.gateways.scheduler.factory.get_scheduler", return_value=scheduler), \
                patch("src.infra.gateways.email.sender.send_external_decision_to_manager", send):
            return DecideExternalLinkUseCase(repo, _make_uow()).execute(
                DecideExternalLinkInput(token="tok", decision=decision, name="Cli", email="cli@x.com", note="ok")
            ), repo

    def test_approve_schedules_publication_and_burns_link(self):
        link = _link()
        scheduler = MagicMock()

        result, repo = self._run(link, scheduler=scheduler)

        assert link.publication.status == PublicationStatus.scheduled
        assert link.publication.content.status == ContentStatus.approved
        assert link.revoked_at is not None
        assert (link.client_name, link.client_email) == ("Cli", "cli@x.com")
        scheduler.create_schedule.assert_called_once_with(
            publication_id=link.publication.id, platform="instagram", scheduled_at=link.publication.scheduled_at
        )
        scheduler.delete_reminders.assert_called_once_with(link.publication.id)
        assert repo.add_event.call_args.args[0].event_type == "approved"
        assert result.decision == "approve"

    def test_reject_cancels_and_deletes_schedule(self):
        link = _link()
        scheduler = MagicMock()

        result, repo = self._run(link, decision="reject", scheduler=scheduler)

        assert link.publication.status == PublicationStatus.canceled
        scheduler.delete_schedule.assert_called_once_with(link.publication.id)
        assert repo.add_event.call_args.args[0].event_type == "rejected"
        assert result.decision == "reject"

    def test_approve_keeps_ready_content_status(self):
        link = _link()
        link.publication.content.status = ContentStatus.ready

        self._run(link)

        assert link.publication.content.status == ContentStatus.ready

    def test_emails_manager_with_past_tense_decision(self):
        creator = MagicMock(email="m@x.com")
        creator.name = "Mari"
        send = MagicMock()

        self._run(_link(), creator=creator, send=send)

        args = send.call_args.args
        assert args[0] == "m@x.com"
        assert args[5] == "approved"
        assert args[6] == "ok"

    def test_no_email_without_creator(self):
        send = MagicMock()

        self._run(_link(), creator=None, send=send)

        send.assert_not_called()

    def test_raises_not_found_for_unknown_token(self):
        repo = MagicMock()
        repo.find_by_token_hash.return_value = None

        with patch("src.infra.gateways.scheduler.factory.get_scheduler", return_value=MagicMock()), \
                pytest.raises(ResourceNotFound):
            DecideExternalLinkUseCase(repo, _make_uow()).execute(
                DecideExternalLinkInput(token="x", decision="approve", name="n", email="e@x.com")
            )

    @pytest.mark.parametrize(
        ("overrides", "message"),
        [({"revoked_at": datetime.now(UTC)}, "already used"), ({"expires_at": datetime.now(UTC) - timedelta(hours=1)}, "expired")],
    )
    def test_raises_gone_for_used_or_expired(self, overrides, message):
        with pytest.raises(Gone, match=message):
            self._run(_link(**overrides))

    def test_raises_conflict_when_not_pending(self):
        link = _link()
        link.publication.status = PublicationStatus.scheduled

        with pytest.raises(Conflict):
            self._run(link)
