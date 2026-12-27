"""Mutações de conteúdo — update, mark ready, delete, seleção de imagens, regenerar/retomar imagens, variante."""

from __future__ import annotations

import os
import re
import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime

from src.application.errors.application.conflict import Conflict
from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.errors.application.unprocessable import Unprocessable
from src.application.errors.http.bad_request import BadRequest
from src.application.services.authorization import (
    assert_workspace_access,
    require_user_id,
)
from src.application.services.image_model_gate import assert_image_model_allowed
from src.application.usecases.content.serializers import enum_value, iso
from src.infra.database.models.legacy.content import ContentStatus
from src.infra.database.repositories.content_repository import ContentRepository
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.infra.gateways.jobs.base import FunctionKey, WorkerKey
from src.kernel.di.injectable import injectable

_UNEDITABLE = {ContentStatus.generating, ContentStatus.archived}
_NON_READY = {ContentStatus.ready, ContentStatus.generating, ContentStatus.failed, ContentStatus.archived}
_DELETABLE = {ContentStatus.draft, ContentStatus.failed}
_REGENERABLE = {ContentStatus.draft.value, ContentStatus.failed.value, ContentStatus.review.value, ContentStatus.approved.value}
_RETRYABLE = {ContentStatus.failed.value, ContentStatus.generating.value}
_PLATFORMS_NEEDING_ADAPTATION = {"instagram"}
_ADJUSTMENT_RE = re.compile(r"\n*\[USER ADJUSTMENT\].*\Z", re.DOTALL)
_MAX_PROMPT_CHARS = 3000


def _dispatcher():
    from src.infra.gateways.jobs.factory import get_worker_dispatcher  # noqa: PLC0415

    return get_worker_dispatcher()


def build_regeneration_prompt(base_prompt: str, instructions: str | None) -> str:
    base = _ADJUSTMENT_RE.sub("", base_prompt).rstrip()
    prompt = f"{base}\n\n[USER ADJUSTMENT] {instructions.strip()}" if instructions and instructions.strip() else base
    return prompt[:_MAX_PROMPT_CHARS]


@dataclass
class UpdateContentInput:
    content_id: str
    account_id: str
    title: str | None = None
    caption: str | None = None
    subject: str | None = None


@injectable
class UpdateContentUseCase:
    def __init__(self, content_repository: ContentRepository, uow: UnitOfWork) -> None:
        self.repo = content_repository
        self.uow = uow

    def execute(self, input: UpdateContentInput) -> dict:
        user_id = require_user_id(input.account_id)
        if input.title is None and input.caption is None and input.subject is None:
            raise Unprocessable("no fields to update")
        with self.uow as session:
            content = self.repo.find_active(uuid.UUID(input.content_id))
            if content is None:
                raise ResourceNotFound("content not found")
            assert_workspace_access(session, content.workspace_id, user_id)
            if content.status in _UNEDITABLE:
                raise Conflict(f"content with status '{enum_value(content.status)}' cannot be edited")
            if self.repo.has_active_publication(content.id):
                raise Conflict("content with an active or published schedule cannot be edited")

            self.repo.add_version(content, self.repo.next_version_number(content.id))
            if input.title is not None:
                content.title = input.title
            if input.caption is not None:
                content.caption = input.caption
            if input.subject is not None:
                content.doc_metadata = {**(content.doc_metadata or {}), "subject": input.subject, "subject_variants": []}
            self.repo.refresh(content)
            return {
                "id": str(content.id),
                "title": content.title,
                "caption": content.caption,
                "status": enum_value(content.status),
                "updated_at": iso(content.updated_at),
            }


@dataclass
class ContentActionInput:
    content_id: str
    account_id: str


@injectable
class MarkContentReadyUseCase:
    def __init__(self, content_repository: ContentRepository, uow: UnitOfWork) -> None:
        self.repo = content_repository
        self.uow = uow

    def execute(self, input: ContentActionInput) -> dict:
        user_id = require_user_id(input.account_id)
        with self.uow as session:
            content = self.repo.find_active(uuid.UUID(input.content_id))
            if content is None:
                raise ResourceNotFound("content not found")
            assert_workspace_access(session, content.workspace_id, user_id)
            if content.status in _NON_READY:
                raise Conflict(f"content cannot be marked as ready from status '{enum_value(content.status)}'")
            content.status = ContentStatus.ready
            self.repo.refresh(content)
            return {"id": str(content.id), "status": enum_value(content.status), "updated_at": iso(content.updated_at)}


@injectable
class DeleteContentUseCase:
    def __init__(self, content_repository: ContentRepository, uow: UnitOfWork) -> None:
        self.repo = content_repository
        self.uow = uow

    def execute(self, input: ContentActionInput) -> dict:
        user_id = require_user_id(input.account_id)
        with self.uow as session:
            content = self.repo.find_active(uuid.UUID(input.content_id))
            if content is None:
                raise ResourceNotFound("content not found")
            assert_workspace_access(session, content.workspace_id, user_id)
            if content.status not in _DELETABLE:
                raise Unprocessable("only draft or failed content can be deleted")

            from src.infra.gateways.storage.s3_image_uploader import (
                delete_images_for_content,  # noqa: PLC0415
            )

            delete_images_for_content(content.workspace_id, content.id)
            content.deleted_at = datetime.now(tz=UTC)
            return {"id": str(content.id)}


@dataclass
class UpdateImageSelectionInput:
    content_id: str
    selected_ids: list[str] = field(default_factory=list)


@injectable
class UpdateImageSelectionUseCase:
    def __init__(self, content_repository: ContentRepository, uow: UnitOfWork) -> None:
        self.repo = content_repository
        self.uow = uow

    def execute(self, input: UpdateImageSelectionInput) -> dict:
        content_id = uuid.UUID(input.content_id)
        selected = {uuid.UUID(i) for i in input.selected_ids}
        with self.uow:
            if self.repo.find_by_id(content_id) is None:
                raise ResourceNotFound("Content not found")
            images = self.repo.images_for_content(content_id)
            unknown = selected - {img.id for img in images}
            if unknown:
                raise BadRequest(f"Image IDs do not belong to this content: {[str(i) for i in unknown]}")
            # Desmarca antes de marcar (flush intermediário) para não violar o unique de `selected`.
            for img in images:
                if img.id not in selected:
                    img.selected = False
            self.repo.flush()
            for img in images:
                if img.id in selected:
                    img.selected = True
            return {"updated": len(images)}


@dataclass
class RegenerateImagesInput:
    content_id: str
    account_id: str
    email: str | None
    instructions: str | None = None
    image_model: str | None = None


@injectable
class RegenerateImagesUseCase:
    def __init__(self, content_repository: ContentRepository, uow: UnitOfWork) -> None:
        self.repo = content_repository
        self.uow = uow

    def execute(self, input: RegenerateImagesInput) -> dict:
        user_id = require_user_id(input.account_id)
        assert_image_model_allowed(input.image_model, input.email)
        content_id = uuid.UUID(input.content_id)
        with self.uow as session:
            content = self.repo.find_active(content_id)
            if content is None:
                raise ResourceNotFound("content not found")
            assert_workspace_access(session, content.workspace_id, user_id)
            if enum_value(content.status) not in _REGENERABLE:
                raise Unprocessable("only draft, failed, review or approved content can be regenerated")
            base_prompt = next((img.generation_prompt for img in self.repo.images_for_content(content_id) if img.generation_prompt), "")
            if not base_prompt:
                raise Unprocessable("no base prompt available to regenerate images")
            new_prompt = build_regeneration_prompt(base_prompt, input.instructions)
            workspace_id = content.workspace_id

            from src.infra.gateways.storage.s3_image_uploader import (
                delete_images_for_content,  # noqa: PLC0415
            )

            delete_images_for_content(workspace_id, content_id)
            self.repo.delete_images(content_id)
            content.status = ContentStatus.generating.value

        payload = {
            "content_id": str(content_id),
            "workspace_id": str(workspace_id),
            "image_prompt": new_prompt,
            "n": int(os.environ.get("IMAGE_BATCH_SIZE", "2")),
        }
        if input.image_model:
            payload["image_model"] = input.image_model
        _dispatcher().dispatch(WorkerKey.content_generate_images, payload)
        return {"content_id": str(content_id), "status": ContentStatus.generating.value}


@injectable
class RetryImagesUseCase:
    def __init__(self, content_repository: ContentRepository, uow: UnitOfWork) -> None:
        self.repo = content_repository
        self.uow = uow

    def execute(self, input: ContentActionInput) -> dict:
        user_id = require_user_id(input.account_id)
        content_id = uuid.UUID(input.content_id)
        with self.uow as session:
            content = self.repo.find_active(content_id)
            if content is None:
                raise ResourceNotFound("content not found")
            assert_workspace_access(session, content.workspace_id, user_id)
            if enum_value(content.status) not in _RETRYABLE:
                raise Unprocessable("only failed or generating content can be retried")
            stored = content.generation_payload
            if not stored:
                raise Unprocessable("no generation payload available to resume")
            workspace_id = content.workspace_id
            content.status = ContentStatus.generating.value

        _dispatcher().dispatch(
            WorkerKey.content_generate_images,
            {"content_id": str(content_id), "workspace_id": str(workspace_id), **stored},
        )
        return {"content_id": str(content_id), "status": ContentStatus.generating.value}


@dataclass
class CreateImageVariantInput:
    content_image_id: str
    platform: str
    crop_box: dict | None = None


@injectable
class CreateImageVariantUseCase:
    """Adapta a imagem para a plataforma via `image_adapter` (invoke síncrono) com cache por (imagem, plataforma)."""

    def __init__(self, content_repository: ContentRepository, uow: UnitOfWork) -> None:
        self.repo = content_repository
        self.uow = uow

    def execute(self, input: CreateImageVariantInput) -> dict:
        if input.platform not in _PLATFORMS_NEEDING_ADAPTATION:
            raise BadRequest(f"Platform '{input.platform}' does not require image adaptation")
        content_image_id = uuid.UUID(input.content_image_id)

        with self.uow:
            image = self.repo.find_image(content_image_id)
            if image is None:
                raise ResourceNotFound(f"ContentImage {content_image_id} not found")
            if input.crop_box is None:
                existing = self.repo.find_variant(content_image_id, input.platform)
                if existing is not None:
                    return {
                        "image_url": existing.image_url,
                        "method": existing.method,
                        "crop_box": existing.crop_box,
                        "model": existing.model,
                    }
            content_id, workspace_id, source_url = image.content.id, image.content.workspace_id, image.image_url

        from src.infra.gateways.jobs.factory import (
            get_function_invoker,  # noqa: PLC0415
        )

        result = get_function_invoker().invoke_sync(
            FunctionKey.image_adapter,
            {
                "content_image_id": str(content_image_id),
                "content_id": str(content_id),
                "workspace_id": str(workspace_id),
                "source_url": source_url,
                "platform": input.platform,
                "crop_box": input.crop_box,
            },
        )

        with self.uow:
            self.repo.replace_variant(
                content_image_id,
                input.platform,
                result["image_url"],
                result["method"],
                result.get("crop_box"),
                model=result.get("model"),
            )
        return {
            "image_url": result["image_url"],
            "method": result["method"],
            "crop_box": result.get("crop_box"),
            "model": result.get("model"),
        }
