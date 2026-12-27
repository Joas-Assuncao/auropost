import uuid
from unittest.mock import MagicMock, patch

import pytest

from src.application.workers.anchor_image_worker import (
    AnchorImageWorkerHandler,
    _validate_anchor_url,
)

_MODULE = "src.application.workers.anchor_image_worker"


class TestValidateAnchorUrl:
    def test_valid_s3_url(self):
        _validate_anchor_url("https://bucket.s3.amazonaws.com/workspace/image.jpg")

    def test_valid_s3_regional_url(self):
        _validate_anchor_url("https://bucket.s3.us-east-1.amazonaws.com/workspace/image.jpg")

    def test_invalid_http_not_https(self):
        with pytest.raises(ValueError, match="must use HTTPS"):
            _validate_anchor_url("http://bucket.s3.amazonaws.com/workspace/image.jpg")

    def test_invalid_host_not_s3(self):
        with pytest.raises(ValueError, match="host not allowed"):
            _validate_anchor_url("https://evil.com/workspace/image.jpg")

    def test_invalid_missing_hostname(self):
        with pytest.raises(ValueError, match="host not allowed"):
            _validate_anchor_url("https:///workspace/image.jpg")


def _make_uow(profile):
    session = MagicMock()
    session.query.return_value.filter.return_value.first.return_value = profile
    uow = MagicMock()
    uow.__enter__ = MagicMock(return_value=session)
    uow.__exit__ = MagicMock(return_value=False)
    return uow


class TestAnchorImageWorkerHandler:
    def test_describes_image_and_marks_done(self):
        profile = MagicMock(anchor_status="processing", anchor_description=None)
        uow = _make_uow(profile)
        provider = MagicMock()
        provider.describe_image.return_value = "a warm rustic scene"

        with patch(f"{_MODULE}._get_provider", return_value=provider):
            AnchorImageWorkerHandler(uow).handle(
                {"workspace_id": str(uuid.uuid4()), "anchor_url": "https://bucket.s3.amazonaws.com/a.png"}
            )

        assert profile.anchor_status == "done"
        assert profile.anchor_description == "a warm rustic scene"

    def test_truncates_description_to_500_chars(self):
        profile = MagicMock()
        uow = _make_uow(profile)
        provider = MagicMock()
        provider.describe_image.return_value = "x" * 600

        with patch(f"{_MODULE}._get_provider", return_value=provider):
            AnchorImageWorkerHandler(uow).handle(
                {"workspace_id": str(uuid.uuid4()), "anchor_url": "https://bucket.s3.amazonaws.com/a.png"}
            )

        assert len(profile.anchor_description) == 500

    def test_invalid_url_marks_failed_without_calling_provider(self):
        profile = MagicMock()
        uow = _make_uow(profile)
        provider = MagicMock()

        with patch(f"{_MODULE}._get_provider", return_value=provider):
            AnchorImageWorkerHandler(uow).handle(
                {"workspace_id": str(uuid.uuid4()), "anchor_url": "https://evil.com/a.png"}
            )

        provider.describe_image.assert_not_called()
        assert profile.anchor_status == "failed"

    def test_provider_failure_marks_failed(self):
        profile = MagicMock()
        uow = _make_uow(profile)
        provider = MagicMock()
        provider.describe_image.side_effect = RuntimeError("api down")

        with patch(f"{_MODULE}._get_provider", return_value=provider):
            AnchorImageWorkerHandler(uow).handle(
                {"workspace_id": str(uuid.uuid4()), "anchor_url": "https://bucket.s3.amazonaws.com/a.png"}
            )

        assert profile.anchor_status == "failed"

    def test_missing_profile_logs_and_returns(self):
        uow = _make_uow(None)
        provider = MagicMock()
        provider.describe_image.return_value = "desc"

        with patch(f"{_MODULE}._get_provider", return_value=provider):
            AnchorImageWorkerHandler(uow).handle(
                {"workspace_id": str(uuid.uuid4()), "anchor_url": "https://bucket.s3.amazonaws.com/a.png"}
            )  # must not raise
