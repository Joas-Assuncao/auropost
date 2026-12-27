import inspect
import uuid
from datetime import UTC, datetime, timedelta
from unittest.mock import MagicMock, patch

from src.application.workers.content_publish_instagram_worker import (
    ContentPublishInstagramWorkerHandler,
)
from src.infra.database.models.legacy.content import ContentType, PublicationStatus
from src.infra.gateways.social.instagram_publisher import MediaCreationError

_MODULE = "src.application.workers.content_publish_instagram_worker"
NOTIFY = f"{_MODULE}.notify_publication_failed"


def _make_event(publication_id=None):
    return {"publication_id": str(publication_id or uuid.uuid4())}


def _make_publication(
    status=PublicationStatus.publishing,
    token_expires_at=None,
    has_social_account=True,
    content_type=ContentType.single,
):
    publication = MagicMock()
    publication.status = status
    publication.id = uuid.uuid4()

    content = MagicMock()
    content.id = uuid.uuid4()
    content.caption = "Test caption"
    content.content_type = content_type
    publication.content = content

    if has_social_account:
        account = MagicMock()
        account.id = uuid.uuid4()
        account.external_id = "17841401097655307"
        account.access_token = "encrypted-token"
        account.token_expires_at = token_expires_at
        publication.social_account = account
    else:
        publication.social_account = None

    return publication


def _make_image(selected=True):
    image = MagicMock()
    image.image_url = "https://s3.example.com/image.jpg"
    image.selected = selected
    return image


def _make_session_with_claim(publication=None, image=None, claim_succeeds=True):
    session = MagicMock()
    session.__enter__ = MagicMock(return_value=session)
    session.__exit__ = MagicMock(return_value=False)

    claim_result = MagicMock()
    claim_result.fetchone.return_value = MagicMock() if claim_succeeds else None
    session.execute.return_value = claim_result

    if publication is not None:
        session.query.return_value.filter.return_value.first.side_effect = [publication, image]
    else:
        session.query.return_value.filter.return_value.first.return_value = None
    return session


class TestContentPublishInstagramWorkerHandler:
    def test_skips_if_claim_fails(self):
        session = _make_session_with_claim(claim_succeeds=False)

        with patch(f"{_MODULE}.session_scope", return_value=session), \
             patch(f"{_MODULE}.asyncio.run") as mock_run:
            ContentPublishInstagramWorkerHandler().handle(_make_event())

        mock_run.assert_not_called()

    def test_success_marks_published_with_external_post_id(self):
        pub = _make_publication()
        image = _make_image()
        pub_id = uuid.uuid4()
        pub.id = pub_id
        event = _make_event(pub_id)

        session1 = _make_session_with_claim(publication=pub, image=image, claim_succeeds=True)
        session1.query.return_value.filter.return_value.first.side_effect = [pub, image, None]

        session2 = MagicMock()
        session2.__enter__ = MagicMock(return_value=session2)
        session2.__exit__ = MagicMock(return_value=False)
        final_pub = MagicMock()
        session2.query.return_value.filter.return_value.first.return_value = final_pub

        with patch(f"{_MODULE}.session_scope", side_effect=[session1, session2]), \
             patch(f"{_MODULE}.decrypt", return_value="raw-token"), \
             patch(f"{_MODULE}.asyncio.run", return_value="post-123"):
            ContentPublishInstagramWorkerHandler().handle(event)

        assert final_pub.status == PublicationStatus.published
        assert final_pub.external_post_id == "post-123"
        assert final_pub.published_at is not None

    def test_marks_failed_if_token_expired(self):
        expired = datetime.now(UTC) - timedelta(hours=1)
        pub = _make_publication(token_expires_at=expired)
        session = _make_session_with_claim(publication=pub, claim_succeeds=True)
        session.query.return_value.filter.return_value.first.return_value = pub

        with patch(f"{_MODULE}.session_scope", return_value=session), \
             patch(f"{_MODULE}.asyncio.run") as mock_run, \
             patch(NOTIFY) as mock_notify:
            ContentPublishInstagramWorkerHandler().handle(_make_event(pub.id))

        mock_run.assert_not_called()
        assert pub.status == PublicationStatus.failed
        mock_notify.assert_called_once()

    def test_marks_failed_if_no_images_at_all(self):
        pub = _make_publication()
        session = _make_session_with_claim(publication=pub, claim_succeeds=True)
        session.query.return_value.filter.return_value.first.side_effect = [pub, None, None]

        with patch(f"{_MODULE}.session_scope", return_value=session), \
             patch(f"{_MODULE}.decrypt", return_value="token"), \
             patch(f"{_MODULE}.asyncio.run") as mock_run, \
             patch(NOTIFY) as mock_notify:
            ContentPublishInstagramWorkerHandler().handle(_make_event(pub.id))

        mock_run.assert_not_called()
        assert pub.status == PublicationStatus.failed
        mock_notify.assert_called_once()

    def test_marks_failed_if_no_social_account(self):
        pub = _make_publication(has_social_account=False)
        session = _make_session_with_claim(publication=pub, claim_succeeds=True)
        session.query.return_value.filter.return_value.first.return_value = pub

        with patch(f"{_MODULE}.session_scope", return_value=session), \
             patch(f"{_MODULE}.asyncio.run") as mock_run, \
             patch(NOTIFY) as mock_notify:
            ContentPublishInstagramWorkerHandler().handle(_make_event(pub.id))

        mock_run.assert_not_called()
        assert pub.status == PublicationStatus.failed
        mock_notify.assert_called_once()

    def test_marks_failed_on_instagram_publish_error(self):
        pub = _make_publication()
        image = _make_image()
        session1 = _make_session_with_claim(publication=pub, image=image, claim_succeeds=True)
        session1.query.return_value.filter.return_value.first.side_effect = [pub, image, None]

        session2 = MagicMock()
        session2.__enter__ = MagicMock(return_value=session2)
        session2.__exit__ = MagicMock(return_value=False)
        failed_pub = MagicMock()
        session2.query.return_value.filter.return_value.first.return_value = failed_pub

        with patch(f"{_MODULE}.session_scope", side_effect=[session1, session2]), \
             patch(f"{_MODULE}.decrypt", return_value="token"), \
             patch(f"{_MODULE}.asyncio.run", side_effect=MediaCreationError("POST /media failed")), \
             patch(NOTIFY) as mock_notify:
            ContentPublishInstagramWorkerHandler().handle(_make_event(pub.id))

        assert failed_pub.status == PublicationStatus.failed
        mock_notify.assert_called_once()

    def test_success_does_not_notify_failure(self):
        pub = _make_publication()
        image = _make_image()
        pub_id = uuid.uuid4()
        pub.id = pub_id
        event = _make_event(pub_id)

        session1 = _make_session_with_claim(publication=pub, image=image, claim_succeeds=True)
        session1.query.return_value.filter.return_value.first.side_effect = [pub, image, None]

        session2 = MagicMock()
        session2.__enter__ = MagicMock(return_value=session2)
        session2.__exit__ = MagicMock(return_value=False)
        final_pub = MagicMock()
        session2.query.return_value.filter.return_value.first.return_value = final_pub

        with patch(f"{_MODULE}.session_scope", side_effect=[session1, session2]), \
             patch(f"{_MODULE}.decrypt", return_value="raw-token"), \
             patch(f"{_MODULE}.asyncio.run", return_value="post-123"), \
             patch(NOTIFY) as mock_notify:
            ContentPublishInstagramWorkerHandler().handle(event)

        assert final_pub.status == PublicationStatus.published
        mock_notify.assert_not_called()

    def test_image_adapter_failure_falls_back_to_base_url(self):
        pub = _make_publication()
        image = _make_image()
        pub_id = uuid.uuid4()
        pub.id = pub_id

        session1 = _make_session_with_claim(publication=pub, image=image, claim_succeeds=True)
        # no cached variant (None) → tries invoker, which raises → falls back to base image_url
        session1.query.return_value.filter.return_value.first.side_effect = [pub, image, None]

        session2 = MagicMock()
        session2.__enter__ = MagicMock(return_value=session2)
        session2.__exit__ = MagicMock(return_value=False)
        final_pub = MagicMock()
        session2.query.return_value.filter.return_value.first.return_value = final_pub

        invoker = MagicMock()
        invoker.invoke_sync.side_effect = RuntimeError("ARN not configured")

        with patch(f"{_MODULE}.session_scope", side_effect=[session1, session2]), \
             patch(f"{_MODULE}.decrypt", return_value="raw-token"), \
             patch("src.infra.gateways.jobs.factory.get_function_invoker", return_value=invoker), \
             patch(f"{_MODULE}.asyncio.run", return_value="post-123") as mock_run:
            ContentPublishInstagramWorkerHandler().handle(_make_event(pub_id))

        assert final_pub.status == PublicationStatus.published
        coro = mock_run.call_args[0][0]
        assert inspect.iscoroutine(coro)
        coro.close()


class TestContentPublishInstagramWorkerCarousel:
    def _make_carousel_session(self, pub, images):
        session = MagicMock()
        session.__enter__ = MagicMock(return_value=session)
        session.__exit__ = MagicMock(return_value=False)

        claim_result = MagicMock()
        claim_result.fetchone.return_value = MagicMock()
        session.execute.return_value = claim_result

        first_side_effects = [pub, images[0]] + [None] * len(images)
        session.query.return_value.filter.return_value.first.side_effect = first_side_effects
        session.query.return_value.filter.return_value.order_by.return_value.all.return_value = images

        return session

    def test_carousel_calls_publish_carousel_with_ordered_urls(self):
        pub = _make_publication(content_type=ContentType.carousel)
        img1 = MagicMock(id=uuid.uuid4(), image_url="https://s3/slide0.jpg", slide_index=0)
        img2 = MagicMock(id=uuid.uuid4(), image_url="https://s3/slide1.jpg", slide_index=1)
        img3 = MagicMock(id=uuid.uuid4(), image_url="https://s3/slide2.jpg", slide_index=2)

        session1 = self._make_carousel_session(pub, [img1, img2, img3])

        session2 = MagicMock()
        session2.__enter__ = MagicMock(return_value=session2)
        session2.__exit__ = MagicMock(return_value=False)
        final_pub = MagicMock()
        session2.query.return_value.filter.return_value.first.return_value = final_pub

        with patch(f"{_MODULE}.session_scope", side_effect=[session1, session2]), \
             patch(f"{_MODULE}.decrypt", return_value="token"), \
             patch(f"{_MODULE}.asyncio.run", return_value="carousel-post-id") as mock_run:
            ContentPublishInstagramWorkerHandler().handle(_make_event(pub.id))

        assert final_pub.status == PublicationStatus.published
        assert final_pub.external_post_id == "carousel-post-id"

        coro = mock_run.call_args[0][0]
        assert inspect.iscoroutine(coro)
        coro.close()

    def test_carousel_with_one_image_falls_back_to_single(self):
        pub = _make_publication(content_type=ContentType.carousel)
        img = MagicMock(id=uuid.uuid4(), image_url="https://s3/only.jpg", slide_index=0)

        session1 = self._make_carousel_session(pub, [img])

        session2 = MagicMock()
        session2.__enter__ = MagicMock(return_value=session2)
        session2.__exit__ = MagicMock(return_value=False)
        final_pub = MagicMock()
        session2.query.return_value.filter.return_value.first.return_value = final_pub

        with patch(f"{_MODULE}.session_scope", side_effect=[session1, session2]), \
             patch(f"{_MODULE}.decrypt", return_value="token"), \
             patch(f"{_MODULE}.asyncio.run", return_value="single-post-id"):
            ContentPublishInstagramWorkerHandler().handle(_make_event(pub.id))

        assert final_pub.status == PublicationStatus.published
        assert final_pub.external_post_id == "single-post-id"
