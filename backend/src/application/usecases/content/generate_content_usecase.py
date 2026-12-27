"""GenerateContentUseCase — POST /content/generate (cria Content em `generating` e despacha o worker)."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from src.application.errors.application.coded_error import CodedError
from src.application.errors.error_code import ErrorCode
from src.application.services.authorization import (
    assert_workspace_access,
    require_user_id,
)
from src.application.services.image_model_gate import assert_image_model_allowed
from src.application.services.quota import assert_can_generate
from src.infra.database.models.legacy.content import Content, ContentStatus
from src.infra.database.repositories.content_repository import ContentRepository
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.infra.gateways.jobs.base import WorkerKey
from src.kernel.di.injectable import injectable


@dataclass
class GenerateContentInput:
    workspace_id: str
    account_id: str
    email: str | None
    topic: str
    content_type: str
    slide_count: int | None
    with_text: bool
    target_keywords: list[str] | None
    word_count: int | None
    objective: str | None
    include_hero_image: bool
    duration_s: int | None
    storyboard: bool
    image_model: str | None


@injectable
class GenerateContentUseCase:
    def __init__(self, content_repository: ContentRepository, uow: UnitOfWork) -> None:
        self.repo = content_repository
        self.uow = uow

    def execute(self, input: GenerateContentInput) -> dict:
        assert_image_model_allowed(input.image_model, input.email)
        user_id = require_user_id(input.account_id)
        workspace_id = uuid.UUID(input.workspace_id)

        # Carousel debita 1 unidade de quota por slide (cada slide é uma
        # imagem gerada); demais formatos debitam 1 unidade no total.
        units = input.slide_count if input.content_type == "carousel" else 1

        with self.uow as session:
            workspace = assert_workspace_access(session, workspace_id, user_id)
            assert_can_generate(session, workspace.organization_id, units=units)
            content = self.repo.add(
                Content(
                    workspace_id=workspace_id,
                    title="",
                    caption="",
                    status=ContentStatus.generating,
                    created_by=user_id,
                    content_type=input.content_type,
                    slide_count=input.slide_count,
                    user_prompt=input.topic,
                )
            )
            content_id = content.id

        from src.infra.gateways.jobs.factory import (
            get_worker_dispatcher,  # noqa: PLC0415
        )

        payload = {
            "content_id": str(content_id),
            "workspace_id": str(workspace_id),
            "topic": input.topic,
            "content_type": input.content_type,
            "slide_count": input.slide_count,
            "with_text": input.with_text,
            "target_keywords": input.target_keywords,
            "word_count": input.word_count,
            "objective": input.objective,
            "include_hero_image": input.include_hero_image,
            "duration_s": input.duration_s,
            "storyboard": input.storyboard,
            "debit_quota": True,
            "image_model": input.image_model,
        }
        if not get_worker_dispatcher().dispatch(WorkerKey.content_generate, payload):
            raise CodedError(502, ErrorCode.GENERATION_DISPATCH_FAILED, "Failed to dispatch content generation job")
        return {"content_id": str(content_id), "status": "generating"}
