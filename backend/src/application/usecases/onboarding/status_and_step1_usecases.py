"""GET /onboarding/status, PUT /onboarding/step/1, POST /media/logo-upload-url."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from src.application.errors.application.unprocessable import Unprocessable
from src.application.usecases.onboarding.common import (
    OnboardingActor,
    log_step_complete,
    workspace_for,
)
from src.infra.database.repositories.onboarding_repository import OnboardingRepository
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.infra.gateways.jobs.base import WorkerKey
from src.kernel.di.injectable import injectable
from src.shared.config.env import AWS_REGION, LOGO_BUCKET, LOGO_KEY_PREFIX

LOGO_ALLOWED_CONTENT_TYPES = {"image/png": "png", "image/jpeg": "jpg", "image/svg+xml": "svg"}
LOGO_PRESIGNED_URL_EXPIRY = 300


@injectable
class GetOnboardingStatusUseCase:
    def __init__(self, onboarding_repository: OnboardingRepository, uow: UnitOfWork) -> None:
        self.repo = onboarding_repository
        self.uow = uow

    def execute(self, actor: OnboardingActor) -> dict:
        with self.uow:
            workspace = workspace_for(self.repo, actor)
            profile = self.repo.get_profile(workspace.id)
            return {
                "workspace_id": str(workspace.id),
                "workspace_name": workspace.name,
                "onboarding_step": workspace.onboarding_step,
                "analysis_status": profile.analysis_status if profile else "pending",
                "onboarding_completed": workspace.onboarding_completed_at is not None,
                "logo_url": workspace.logo_url,
                "site_url": workspace.site_url,
                "instagram_url": workspace.instagram_url,
                "industry": workspace.industry,
                "timezone": workspace.timezone,
            }


@dataclass
class SaveStep1Input:
    actor: OnboardingActor
    name: str
    industry: str
    timezone: str
    logo_url: str | None = None
    site_url: str | None = None
    instagram_url: str | None = None


@injectable
class SaveStep1UseCase:
    def __init__(self, onboarding_repository: OnboardingRepository, uow: UnitOfWork) -> None:
        self.repo = onboarding_repository
        self.uow = uow

    def execute(self, input: SaveStep1Input) -> dict:
        with self.uow:
            workspace = workspace_for(self.repo, input.actor)
            workspace.name = input.name
            workspace.industry = input.industry
            workspace.timezone = input.timezone
            logo_changed = bool(input.logo_url) and input.logo_url != workspace.logo_url
            if logo_changed:
                workspace.logo_url = input.logo_url
            if input.site_url:
                workspace.site_url = input.site_url
            if input.instagram_url:
                workspace.instagram_url = input.instagram_url
            if workspace.onboarding_step == 0:
                workspace.onboarding_step = 1

            analysis_queued = bool(input.site_url or input.instagram_url)
            profile = self.repo.get_or_create_profile(
                workspace.id, default_analysis_status="pending" if analysis_queued else "done"
            )
            if not analysis_queued and profile.analysis_status == "pending":
                profile.analysis_status = "done"
            should_dispatch = analysis_queued and profile.analysis_status == "pending"
            if logo_changed:
                profile.logo_status = "processing"
            workspace_id, onboarding_step = workspace.id, workspace.onboarding_step

        from src.infra.gateways.jobs.factory import (
            get_worker_dispatcher,  # noqa: PLC0415
        )

        dispatcher = get_worker_dispatcher()
        if should_dispatch:
            dispatcher.dispatch(
                WorkerKey.analysis,
                {"workspace_id": str(workspace_id), "site_url": input.site_url, "instagram_url": input.instagram_url},
            )
        if logo_changed:
            dispatcher.dispatch(WorkerKey.logo_describe, {"workspace_id": str(workspace_id), "logo_url": input.logo_url})

        log_step_complete(1, workspace_id)
        return {"workspace_id": str(workspace_id), "onboarding_step": onboarding_step, "analysis_queued": analysis_queued}


@dataclass
class CreateLogoUploadUrlInput:
    workspace_id: str
    content_type: str


@injectable
class CreateLogoUploadUrlUseCase:
    def execute(self, input: CreateLogoUploadUrlInput) -> dict:
        if not LOGO_BUCKET:
            raise Unprocessable("LOGO_BUCKET is not configured")
        extension = LOGO_ALLOWED_CONTENT_TYPES.get(input.content_type)
        if extension is None:
            raise Unprocessable(
                f"Content type {input.content_type!r} not allowed. Allowed: {set(LOGO_ALLOWED_CONTENT_TYPES)}"
            )
        key = f"{LOGO_KEY_PREFIX}{input.workspace_id}/{uuid.uuid4()}.{extension}"

        from src.infra.gateways.storage.s3_object_store import (
            generate_presigned_put_url,  # noqa: PLC0415
        )

        upload_url = generate_presigned_put_url(LOGO_BUCKET, key, input.content_type, LOGO_PRESIGNED_URL_EXPIRY)
        return {"upload_url": upload_url, "logo_url": f"https://{LOGO_BUCKET}.s3.{AWS_REGION}.amazonaws.com/{key}"}
