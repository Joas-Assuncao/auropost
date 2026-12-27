"""POST /media/anchor-upload-url, POST /media/anchor-confirm, DELETE /media/anchor."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.errors.application.unprocessable import Unprocessable
from src.infra.database.repositories.onboarding_repository import OnboardingRepository
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.infra.gateways.jobs.base import WorkerKey
from src.kernel.di.injectable import injectable
from src.shared.config.env import AWS_REGION, LOGO_BUCKET

ANCHOR_KEY_PREFIX = "anchors/"
ANCHOR_PRESIGNED_URL_EXPIRY = 300
ANCHOR_ALLOWED_CONTENT_TYPES = {"image/png": "png", "image/jpeg": "jpg"}


@dataclass
class CreateAnchorUploadUrlInput:
    workspace_id: str
    content_type: str


@injectable
class CreateAnchorUploadUrlUseCase:
    def execute(self, input: CreateAnchorUploadUrlInput) -> dict:
        if not LOGO_BUCKET:
            raise Unprocessable("LOGO_BUCKET is not configured")
        extension = ANCHOR_ALLOWED_CONTENT_TYPES.get(input.content_type)
        if extension is None:
            raise Unprocessable(
                f"Content type {input.content_type!r} not allowed. Allowed: {set(ANCHOR_ALLOWED_CONTENT_TYPES)}"
            )
        key = f"{ANCHOR_KEY_PREFIX}{input.workspace_id}/{uuid.uuid4()}.{extension}"

        from src.infra.gateways.storage.s3_object_store import (
            generate_presigned_put_url,  # noqa: PLC0415
        )

        upload_url = generate_presigned_put_url(LOGO_BUCKET, key, input.content_type, ANCHOR_PRESIGNED_URL_EXPIRY)
        return {"upload_url": upload_url, "anchor_url": f"https://{LOGO_BUCKET}.s3.{AWS_REGION}.amazonaws.com/{key}"}


@dataclass
class ConfirmAnchorInput:
    workspace_id: str
    anchor_url: str


@injectable
class ConfirmAnchorUseCase:
    def __init__(self, onboarding_repository: OnboardingRepository, uow: UnitOfWork) -> None:
        self.repo = onboarding_repository
        self.uow = uow

    def execute(self, input: ConfirmAnchorInput) -> dict:
        workspace_id = uuid.UUID(input.workspace_id)
        with self.uow:
            profile = self.repo.get_profile(workspace_id)
            if profile is None:
                raise ResourceNotFound("OnboardingProfile not found")
            profile.anchor_image_url = input.anchor_url
            profile.anchor_description = None
            profile.anchor_status = "processing"

        from src.infra.gateways.jobs.factory import (
            get_worker_dispatcher,  # noqa: PLC0415
        )

        get_worker_dispatcher().dispatch(
            WorkerKey.anchor_image,
            {"workspace_id": input.workspace_id, "anchor_url": input.anchor_url},
        )
        return {"anchor_status": "processing"}


@dataclass
class DeleteAnchorInput:
    workspace_id: str


@injectable
class DeleteAnchorUseCase:
    def __init__(self, onboarding_repository: OnboardingRepository, uow: UnitOfWork) -> None:
        self.repo = onboarding_repository
        self.uow = uow

    def execute(self, input: DeleteAnchorInput) -> dict:
        workspace_id = uuid.UUID(input.workspace_id)
        with self.uow:
            profile = self.repo.get_profile(workspace_id)
            if profile is None:
                raise ResourceNotFound("OnboardingProfile not found")
            profile.anchor_image_url = None
            profile.anchor_description = None
            profile.anchor_status = "pending"
        return {"ok": True}
