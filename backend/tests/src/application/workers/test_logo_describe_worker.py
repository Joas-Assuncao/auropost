import uuid
from unittest.mock import MagicMock, patch

from src.application.workers.logo_describe_worker import LogoDescribeWorkerHandler

_MODULE = "src.application.workers.logo_describe_worker"


def _make_uow(profile):
    session = MagicMock()
    session.query.return_value.filter.return_value.first.return_value = profile
    uow = MagicMock()
    uow.__enter__ = MagicMock(return_value=session)
    uow.__exit__ = MagicMock(return_value=False)
    return uow


class TestLogoDescribeWorkerHandler:
    def test_describes_logo_and_marks_done(self):
        profile = MagicMock(logo_status="processing", logo_description=None)
        uow = _make_uow(profile)
        provider = MagicMock()
        provider.describe_image.return_value = "a purple robot mascot"

        with patch(f"{_MODULE}._get_provider", return_value=provider):
            LogoDescribeWorkerHandler(uow).handle(
                {"workspace_id": str(uuid.uuid4()), "logo_url": "https://cdn.example.com/logo.png"}
            )

        assert profile.logo_status == "done"
        assert profile.logo_description == "a purple robot mascot"

    def test_truncates_description_to_400_chars(self):
        profile = MagicMock()
        uow = _make_uow(profile)
        provider = MagicMock()
        provider.describe_image.return_value = "x" * 500

        with patch(f"{_MODULE}._get_provider", return_value=provider):
            LogoDescribeWorkerHandler(uow).handle(
                {"workspace_id": str(uuid.uuid4()), "logo_url": "https://cdn.example.com/logo.png"}
            )

        assert len(profile.logo_description) == 400

    def test_provider_failure_marks_failed(self):
        profile = MagicMock()
        uow = _make_uow(profile)
        provider = MagicMock()
        provider.describe_image.side_effect = RuntimeError("api down")

        with patch(f"{_MODULE}._get_provider", return_value=provider):
            LogoDescribeWorkerHandler(uow).handle(
                {"workspace_id": str(uuid.uuid4()), "logo_url": "https://cdn.example.com/logo.png"}
            )

        assert profile.logo_status == "failed"

    def test_missing_profile_logs_and_returns(self):
        uow = _make_uow(None)
        provider = MagicMock()
        provider.describe_image.return_value = "desc"

        with patch(f"{_MODULE}._get_provider", return_value=provider):
            LogoDescribeWorkerHandler(uow).handle(
                {"workspace_id": str(uuid.uuid4()), "logo_url": "https://cdn.example.com/logo.png"}
            )  # must not raise
