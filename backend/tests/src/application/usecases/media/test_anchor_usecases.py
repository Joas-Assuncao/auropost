from __future__ import annotations

import uuid
from unittest.mock import MagicMock, patch

import pytest

from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.errors.application.unprocessable import Unprocessable
from src.application.usecases.media.anchor_usecases import (
    ConfirmAnchorInput,
    ConfirmAnchorUseCase,
    CreateAnchorUploadUrlInput,
    CreateAnchorUploadUrlUseCase,
    DeleteAnchorInput,
    DeleteAnchorUseCase,
)

_USECASE_MODULE = "src.application.usecases.media.anchor_usecases"


def _make_uow():
    uow = MagicMock()
    uow.__enter__ = MagicMock(return_value=MagicMock())
    uow.__exit__ = MagicMock(return_value=False)
    return uow


def _repo(profile=None):
    repo = MagicMock()
    repo.get_profile.return_value = profile
    return repo


def _profile():
    profile = MagicMock()
    profile.anchor_image_url = None
    profile.anchor_description = "old description"
    profile.anchor_status = "ready"
    return profile


class TestCreateAnchorUploadUrlUseCase:
    def test_returns_presigned_and_public_urls(self):
        with (
            patch(f"{_USECASE_MODULE}.LOGO_BUCKET", "bucket"),
            patch(f"{_USECASE_MODULE}.AWS_REGION", "sa-east-1"),
            patch(
                "src.infra.gateways.storage.s3_object_store.generate_presigned_put_url",
                return_value="https://put",
            ) as presign,
        ):
            result = CreateAnchorUploadUrlUseCase().execute(CreateAnchorUploadUrlInput("ws1", "image/png"))

        assert result["upload_url"] == "https://put"
        assert result["anchor_url"].startswith("https://bucket.s3.sa-east-1.amazonaws.com/anchors/ws1/")
        assert result["anchor_url"].endswith(".png")
        bucket, key, content_type, expires = presign.call_args.args
        assert (bucket, content_type, expires) == ("bucket", "image/png", 300)
        assert key.startswith("anchors/ws1/")

    def test_rejects_unsupported_content_type(self):
        with patch(f"{_USECASE_MODULE}.LOGO_BUCKET", "bucket"), pytest.raises(Unprocessable):
            CreateAnchorUploadUrlUseCase().execute(CreateAnchorUploadUrlInput("ws1", "image/gif"))

    def test_rejects_when_bucket_missing(self):
        with patch(f"{_USECASE_MODULE}.LOGO_BUCKET", ""), pytest.raises(Unprocessable):
            CreateAnchorUploadUrlUseCase().execute(CreateAnchorUploadUrlInput("ws1", "image/png"))


class TestConfirmAnchorUseCase:
    def test_marks_processing_and_dispatches_worker(self):
        profile = _profile()
        workspace_id = uuid.uuid4()
        dispatcher = MagicMock()
        with patch("src.infra.gateways.jobs.factory.get_worker_dispatcher", return_value=dispatcher):
            result = ConfirmAnchorUseCase(_repo(profile), _make_uow()).execute(
                ConfirmAnchorInput(workspace_id=str(workspace_id), anchor_url="https://cdn/a.png")
            )

        assert result == {"anchor_status": "processing"}
        assert (profile.anchor_image_url, profile.anchor_description, profile.anchor_status) == (
            "https://cdn/a.png", None, "processing",
        )
        key, payload = dispatcher.dispatch.call_args.args
        assert key == "anchor_image"
        assert payload == {"workspace_id": str(workspace_id), "anchor_url": "https://cdn/a.png"}

    def test_missing_profile_is_404(self):
        with pytest.raises(ResourceNotFound):
            ConfirmAnchorUseCase(_repo(None), _make_uow()).execute(
                ConfirmAnchorInput(workspace_id=str(uuid.uuid4()), anchor_url="https://cdn/a.png")
            )


class TestDeleteAnchorUseCase:
    def test_resets_profile_fields(self):
        profile = _profile()

        result = DeleteAnchorUseCase(_repo(profile), _make_uow()).execute(
            DeleteAnchorInput(workspace_id=str(uuid.uuid4()))
        )

        assert result == {"ok": True}
        assert (profile.anchor_image_url, profile.anchor_description, profile.anchor_status) == (None, None, "pending")

    def test_missing_profile_is_404(self):
        with pytest.raises(ResourceNotFound):
            DeleteAnchorUseCase(_repo(None), _make_uow()).execute(DeleteAnchorInput(workspace_id=str(uuid.uuid4())))
