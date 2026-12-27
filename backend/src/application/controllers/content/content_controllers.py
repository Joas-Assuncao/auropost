"""Controllers do domínio content (todos privados)."""

from __future__ import annotations

from pydantic import BaseModel

from src.application.contracts.controller import Response, SyncController
from src.application.controllers.content.schemas import (
    ContentGenerateBody,
    ExportQuery,
    ImageVariantBody,
    ListContentsQuery,
    RegenerateImagesBody,
    UpdateContentBody,
    UpdateImagesBody,
)
from src.application.usecases.content.generate_content_usecase import (
    GenerateContentInput,
    GenerateContentUseCase,
)
from src.application.usecases.content.mutate_content_usecases import (
    ContentActionInput,
    CreateImageVariantInput,
    CreateImageVariantUseCase,
    DeleteContentUseCase,
    MarkContentReadyUseCase,
    RegenerateImagesInput,
    RegenerateImagesUseCase,
    RetryImagesUseCase,
    UpdateContentInput,
    UpdateContentUseCase,
    UpdateImageSelectionInput,
    UpdateImageSelectionUseCase,
)
from src.application.usecases.content.read_content_usecases import (
    ExportContentInput,
    ExportContentUseCase,
    GetContentInput,
    GetContentUseCase,
    ListContentsInput,
    ListContentsUseCase,
    ListImageModelsInput,
    ListImageModelsUseCase,
)
from src.kernel.di.injectable import injectable


class _ContentParams(BaseModel):
    content_id: str


class _WorkspaceParams(BaseModel):
    workspace_id: str


class _ImageParams(BaseModel):
    content_image_id: str


@injectable
class GenerateContentController(SyncController):
    requires_auth = True
    body_schema = ContentGenerateBody

    def __init__(self, generate_content_usecase: GenerateContentUseCase) -> None:
        self.usecase = generate_content_usecase

    def handle(self, body: ContentGenerateBody, params, query, account_id, _cookies=None) -> Response:
        data = self.usecase.execute(
            GenerateContentInput(
                workspace_id=str(body.workspace_id),
                account_id=account_id,
                email=self.request.email,
                topic=body.topic,
                content_type=body.content_type,
                slide_count=body.slide_count,
                with_text=body.with_text,
                target_keywords=body.target_keywords,
                word_count=body.word_count,
                objective=body.objective,
                include_hero_image=body.include_hero_image,
                duration_s=body.duration_s,
                storyboard=body.storyboard,
                image_model=body.image_model,
            )
        )
        return Response(status_code=200, body=data)


@injectable
class ListImageModelsController(SyncController):
    requires_auth = True

    def __init__(self, list_image_models_usecase: ListImageModelsUseCase) -> None:
        self.usecase = list_image_models_usecase

    def handle(self, body, params, query, account_id, _cookies=None) -> Response:
        return Response(status_code=200, body=self.usecase.execute(ListImageModelsInput(email=self.request.email)))


@injectable
class GetContentController(SyncController):
    requires_auth = True
    params_schema = _ContentParams

    def __init__(self, get_content_usecase: GetContentUseCase) -> None:
        self.usecase = get_content_usecase

    def handle(self, body, params: _ContentParams, query, account_id, _cookies=None) -> Response:
        return Response(
            status_code=200,
            body=self.usecase.execute(GetContentInput(content_id=params.content_id, account_id=account_id)),
        )


@injectable
class ListContentsController(SyncController):
    requires_auth = True
    params_schema = _WorkspaceParams
    query_schema = ListContentsQuery

    def __init__(self, list_contents_usecase: ListContentsUseCase) -> None:
        self.usecase = list_contents_usecase

    def handle(self, body, params: _WorkspaceParams, query: ListContentsQuery, account_id, _cookies=None) -> Response:
        data = self.usecase.execute(
            ListContentsInput(
                workspace_id=params.workspace_id, account_id=account_id, limit=query.limit, cursor=query.cursor
            )
        )
        return Response(status_code=200, body=data, headers={"Cache-Control": "private, max-age=300"})


@injectable
class ExportContentController(SyncController):
    requires_auth = True
    params_schema = _ContentParams
    query_schema = ExportQuery

    def __init__(self, export_content_usecase: ExportContentUseCase) -> None:
        self.usecase = export_content_usecase

    def handle(self, body, params: _ContentParams, query: ExportQuery, account_id, _cookies=None) -> Response:
        exported = self.usecase.execute(
            ExportContentInput(content_id=params.content_id, account_id=account_id, format=query.format)
        )
        return Response(
            status_code=200,
            raw_body=exported.text,
            headers={
                "Content-Type": exported.mime_type,
                "Content-Disposition": f'attachment; filename="{exported.filename}"',
            },
        )


@injectable
class MarkContentReadyController(SyncController):
    requires_auth = True
    params_schema = _ContentParams

    def __init__(self, mark_content_ready_usecase: MarkContentReadyUseCase) -> None:
        self.usecase = mark_content_ready_usecase

    def handle(self, body, params: _ContentParams, query, account_id, _cookies=None) -> Response:
        return Response(status_code=200, body=self.usecase.execute(ContentActionInput(params.content_id, account_id)))


@injectable
class UpdateContentController(SyncController):
    requires_auth = True
    params_schema = _ContentParams
    body_schema = UpdateContentBody

    def __init__(self, update_content_usecase: UpdateContentUseCase) -> None:
        self.usecase = update_content_usecase

    def handle(self, body: UpdateContentBody, params: _ContentParams, query, account_id, _cookies=None) -> Response:
        data = self.usecase.execute(
            UpdateContentInput(
                content_id=params.content_id,
                account_id=account_id,
                title=body.title,
                caption=body.caption,
                subject=body.subject,
            )
        )
        return Response(status_code=200, body=data)


@injectable
class DeleteContentController(SyncController):
    requires_auth = True
    params_schema = _ContentParams

    def __init__(self, delete_content_usecase: DeleteContentUseCase) -> None:
        self.usecase = delete_content_usecase

    def handle(self, body, params: _ContentParams, query, account_id, _cookies=None) -> Response:
        return Response(status_code=200, body=self.usecase.execute(ContentActionInput(params.content_id, account_id)))


@injectable
class UpdateImagesController(SyncController):
    requires_auth = True
    params_schema = _ContentParams
    body_schema = UpdateImagesBody

    def __init__(self, update_image_selection_usecase: UpdateImageSelectionUseCase) -> None:
        self.usecase = update_image_selection_usecase

    def handle(self, body: UpdateImagesBody, params: _ContentParams, query, account_id, _cookies=None) -> Response:
        data = self.usecase.execute(
            UpdateImageSelectionInput(content_id=params.content_id, selected_ids=[str(i) for i in body.selected_ids])
        )
        return Response(status_code=200, body=data)


@injectable
class RegenerateImagesController(SyncController):
    requires_auth = True
    params_schema = _ContentParams
    body_schema = RegenerateImagesBody

    def __init__(self, regenerate_images_usecase: RegenerateImagesUseCase) -> None:
        self.usecase = regenerate_images_usecase

    def handle(self, body: RegenerateImagesBody, params: _ContentParams, query, account_id, _cookies=None) -> Response:
        data = self.usecase.execute(
            RegenerateImagesInput(
                content_id=params.content_id,
                account_id=account_id,
                email=self.request.email,
                instructions=body.instructions,
                image_model=body.image_model,
            )
        )
        return Response(status_code=200, body=data)


@injectable
class RetryImagesController(SyncController):
    requires_auth = True
    params_schema = _ContentParams

    def __init__(self, retry_images_usecase: RetryImagesUseCase) -> None:
        self.usecase = retry_images_usecase

    def handle(self, body, params: _ContentParams, query, account_id, _cookies=None) -> Response:
        return Response(status_code=200, body=self.usecase.execute(ContentActionInput(params.content_id, account_id)))


@injectable
class CreateImageVariantController(SyncController):
    requires_auth = True
    params_schema = _ImageParams
    body_schema = ImageVariantBody

    def __init__(self, create_image_variant_usecase: CreateImageVariantUseCase) -> None:
        self.usecase = create_image_variant_usecase

    def handle(self, body: ImageVariantBody, params: _ImageParams, query, account_id, _cookies=None) -> Response:
        data = self.usecase.execute(
            CreateImageVariantInput(content_image_id=params.content_image_id, platform=body.platform, crop_box=body.crop_box)
        )
        return Response(status_code=200, body=data)
