"""Controllers de mutação de ideas — POST/PATCH/DELETE /ideas… (privados)."""

from __future__ import annotations

from pydantic import BaseModel

from src.application.contracts.controller import Response, SyncController
from src.application.controllers.idea.schemas.idea_bodies import (
    CreateIdeaBody,
    ReferenceUploadUrlBody,
    UpdateIdeaBody,
    UpdateIdeaStatusBody,
)
from src.application.usecases.idea.create_idea_usecase import (
    CreateIdeaInput,
    CreateIdeaUseCase,
)
from src.application.usecases.idea.create_reference_upload_url_usecase import (
    CreateReferenceUploadUrlInput,
    CreateReferenceUploadUrlUseCase,
)
from src.application.usecases.idea.delete_idea_usecase import (
    DeleteIdeaInput,
    DeleteIdeaUseCase,
)
from src.application.usecases.idea.update_idea_status_usecase import (
    UpdateIdeaStatusInput,
    UpdateIdeaStatusUseCase,
)
from src.application.usecases.idea.update_idea_usecase import (
    UpdateIdeaInput,
    UpdateIdeaUseCase,
)
from src.kernel.di.injectable import injectable


class _IdeaParams(BaseModel):
    idea_id: str


@injectable
class CreateIdeaController(SyncController):
    requires_auth = True
    body_schema = CreateIdeaBody

    def __init__(self, create_idea_usecase: CreateIdeaUseCase) -> None:
        self.usecase = create_idea_usecase

    def handle(self, body: CreateIdeaBody, params, query, account_id, _cookies=None) -> Response:
        data = self.usecase.execute(
            CreateIdeaInput(
                workspace_id=body.workspace_id,
                account_id=account_id,
                title=body.title,
                description=body.description,
                priority=body.priority.value,
                channel_suggestions=body.channel_suggestions,
                reference_url=body.reference_url,
            )
        )
        return Response(status_code=201, body=data)


@injectable
class UpdateIdeaController(SyncController):
    requires_auth = True
    body_schema = UpdateIdeaBody
    params_schema = _IdeaParams

    def __init__(self, update_idea_usecase: UpdateIdeaUseCase) -> None:
        self.usecase = update_idea_usecase

    def handle(self, body: UpdateIdeaBody, params: _IdeaParams, query, account_id, _cookies=None) -> Response:
        changes = body.model_dump(exclude_none=True)
        if "priority" in changes:
            changes["priority"] = body.priority.value
        data = self.usecase.execute(
            UpdateIdeaInput(idea_id=params.idea_id, account_id=account_id, changes=changes)
        )
        return Response(status_code=200, body=data)


@injectable
class UpdateIdeaStatusController(SyncController):
    requires_auth = True
    body_schema = UpdateIdeaStatusBody
    params_schema = _IdeaParams

    def __init__(self, update_idea_status_usecase: UpdateIdeaStatusUseCase) -> None:
        self.usecase = update_idea_status_usecase

    def handle(self, body: UpdateIdeaStatusBody, params: _IdeaParams, query, account_id, _cookies=None) -> Response:
        data = self.usecase.execute(
            UpdateIdeaStatusInput(idea_id=params.idea_id, account_id=account_id, status=body.status.value)
        )
        return Response(status_code=200, body=data)


@injectable
class DeleteIdeaController(SyncController):
    requires_auth = True
    params_schema = _IdeaParams

    def __init__(self, delete_idea_usecase: DeleteIdeaUseCase) -> None:
        self.usecase = delete_idea_usecase

    def handle(self, body, params: _IdeaParams, query, account_id, _cookies=None) -> Response:
        self.usecase.execute(DeleteIdeaInput(idea_id=params.idea_id, account_id=account_id))
        return Response(status_code=204)


@injectable
class CreateReferenceUploadUrlController(SyncController):
    requires_auth = True
    body_schema = ReferenceUploadUrlBody
    params_schema = _IdeaParams

    def __init__(self, create_reference_upload_url_usecase: CreateReferenceUploadUrlUseCase) -> None:
        self.usecase = create_reference_upload_url_usecase

    def handle(self, body: ReferenceUploadUrlBody, params: _IdeaParams, query, account_id, _cookies=None) -> Response:
        result = self.usecase.execute(
            CreateReferenceUploadUrlInput(
                idea_id=params.idea_id,
                account_id=account_id,
                file_name=body.file_name,
                file_type=body.file_type,
                file_size=body.file_size,
            )
        )
        return Response(
            status_code=201,
            body={
                "upload_url": result.upload_url,
                "s3_key": result.s3_key,
                "s3_bucket": result.s3_bucket,
                "file_id": str(result.file_id),
                "expires_in": result.expires_in,
            },
        )
