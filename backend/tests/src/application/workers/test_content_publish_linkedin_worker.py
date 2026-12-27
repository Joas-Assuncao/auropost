import uuid
from datetime import UTC, datetime, timedelta
from unittest.mock import MagicMock, patch

from src.application.workers.content_publish_linkedin_worker import (
    ContentPublishLinkedinWorkerHandler,
)
from src.infra.database.models.legacy.content import PublicationStatus
from src.infra.gateways.social.linkedin_publisher import LinkedInPublishError

_MODULE = "src.application.workers.content_publish_linkedin_worker"


def _make_event(publication_id=None):
    return {"publication_id": str(publication_id or uuid.uuid4())}


def _make_publication(status=PublicationStatus.publishing, token_expires_at=None, has_social_account=True):
    publication = MagicMock()
    publication.status = status
    publication.id = uuid.uuid4()

    content = MagicMock()
    content.id = uuid.uuid4()
    content.caption = "Meu post no LinkedIn"
    publication.content = content

    if has_social_account:
        account = MagicMock()
        account.id = uuid.uuid4()
        account.external_id = "abc123sub"
        account.access_token = "encrypted-token"
        account.token_expires_at = token_expires_at
        publication.social_account = account
    else:
        publication.social_account = None

    return publication


def _make_image():
    image = MagicMock()
    image.image_url = "https://s3.example.com/image.jpg"
    image.selected = True
    return image


def _make_session_with_claim(claim_succeeds=True):
    session = MagicMock()
    session.__enter__ = MagicMock(return_value=session)
    session.__exit__ = MagicMock(return_value=False)
    claim_result = MagicMock()
    claim_result.fetchone.return_value = MagicMock() if claim_succeeds else None
    session.execute.return_value = claim_result
    return session


class TestContentPublishLinkedinWorkerHandler:
    def test_skips_if_claim_fails(self):
        session = _make_session_with_claim(claim_succeeds=False)

        with patch(f"{_MODULE}.session_scope", return_value=session), \
             patch(f"{_MODULE}.asyncio.run") as mock_run:
            ContentPublishLinkedinWorkerHandler().handle(_make_event())

        mock_run.assert_not_called()

    def test_success_marks_published_with_external_post_id(self):
        pub = _make_publication()
        image = _make_image()
        pub_id = uuid.uuid4()
        pub.id = pub_id
        event = _make_event(pub_id)

        session1 = _make_session_with_claim(claim_succeeds=True)
        session1.query.return_value.filter.return_value.first.side_effect = [pub, image]

        session2 = MagicMock()
        session2.__enter__ = MagicMock(return_value=session2)
        session2.__exit__ = MagicMock(return_value=False)
        final_pub = MagicMock()
        session2.query.return_value.filter.return_value.first.return_value = final_pub

        with patch(f"{_MODULE}.session_scope", side_effect=[session1, session2]), \
             patch(f"{_MODULE}.decrypt", return_value="raw-token"), \
             patch(f"{_MODULE}.asyncio.run", return_value="urn:li:share:123"):
            ContentPublishLinkedinWorkerHandler().handle(event)

        assert final_pub.status == PublicationStatus.published
        assert final_pub.external_post_id == "urn:li:share:123"
        assert final_pub.published_at is not None

    def test_marks_failed_if_no_social_account(self):
        pub = _make_publication(has_social_account=False)
        session = _make_session_with_claim(claim_succeeds=True)
        session.query.return_value.filter.return_value.first.return_value = pub

        with patch(f"{_MODULE}.session_scope", return_value=session), \
             patch(f"{_MODULE}.asyncio.run") as mock_run:
            ContentPublishLinkedinWorkerHandler().handle(_make_event(pub.id))

        mock_run.assert_not_called()
        assert pub.status == PublicationStatus.failed

    def test_marks_failed_if_token_expired(self):
        expired = datetime.now(UTC) - timedelta(hours=1)
        pub = _make_publication(token_expires_at=expired)
        session = _make_session_with_claim(claim_succeeds=True)
        session.query.return_value.filter.return_value.first.return_value = pub

        with patch(f"{_MODULE}.session_scope", return_value=session), \
             patch(f"{_MODULE}.asyncio.run") as mock_run:
            ContentPublishLinkedinWorkerHandler().handle(_make_event(pub.id))

        mock_run.assert_not_called()
        assert pub.status == PublicationStatus.failed

    def test_marks_failed_if_no_selected_image(self):
        pub = _make_publication()
        session = _make_session_with_claim(claim_succeeds=True)
        session.query.return_value.filter.return_value.first.side_effect = [pub, None]

        with patch(f"{_MODULE}.session_scope", return_value=session), \
             patch(f"{_MODULE}.decrypt", return_value="token"), \
             patch(f"{_MODULE}.asyncio.run") as mock_run:
            ContentPublishLinkedinWorkerHandler().handle(_make_event(pub.id))

        mock_run.assert_not_called()
        assert pub.status == PublicationStatus.failed

    def test_marks_failed_on_linkedin_publish_error(self):
        pub = _make_publication()
        image = _make_image()
        session1 = _make_session_with_claim(claim_succeeds=True)
        session1.query.return_value.filter.return_value.first.side_effect = [pub, image]

        session2 = MagicMock()
        session2.__enter__ = MagicMock(return_value=session2)
        session2.__exit__ = MagicMock(return_value=False)
        failed_pub = MagicMock()
        session2.query.return_value.filter.return_value.first.return_value = failed_pub

        with patch(f"{_MODULE}.session_scope", side_effect=[session1, session2]), \
             patch(f"{_MODULE}.decrypt", return_value="token"), \
             patch(f"{_MODULE}.asyncio.run", side_effect=LinkedInPublishError("POST /rest/posts failed")):
            ContentPublishLinkedinWorkerHandler().handle(_make_event(pub.id))

        assert failed_pub.status == PublicationStatus.failed
