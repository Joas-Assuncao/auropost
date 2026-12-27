"""Controllers do domínio media (âncora visual da marca; workspace_id vem no body)."""

from __future__ import annotations

from src.application.contracts.controller import Response, SyncController
from src.application.controllers.media.schemas import (
    AnchorConfirmBody,
    AnchorDeleteBody,
    AnchorUploadUrlBody,
)
from src.application.usecases.media.anchor_usecases import (
    ConfirmAnchorInput,
    ConfirmAnchorUseCase,
    CreateAnchorUploadUrlInput,
    CreateAnchorUploadUrlUseCase,
    DeleteAnchorInput,
    DeleteAnchorUseCase,
)
from src.kernel.di.injectable import injectable


class _MediaController(SyncController):
    requires_auth = True


@injectable
class AnchorUploadUrlController(_MediaController):
    body_schema = AnchorUploadUrlBody

    def __init__(self, create_anchor_upload_url_usecase: CreateAnchorUploadUrlUseCase) -> None:
        self.usecase = create_anchor_upload_url_usecase

    def handle(self, body: AnchorUploadUrlBody, params, query, account_id, _cookies=None) -> Response:
        data = self.usecase.execute(
            CreateAnchorUploadUrlInput(workspace_id=body.workspace_id, content_type=body.content_type)
        )
        return Response(status_code=200, body=data)


@injectable
class AnchorConfirmController(_MediaController):
    body_schema = AnchorConfirmBody

    def __init__(self, confirm_anchor_usecase: ConfirmAnchorUseCase) -> None:
        self.usecase = confirm_anchor_usecase

    def handle(self, body: AnchorConfirmBody, params, query, account_id, _cookies=None) -> Response:
        data = self.usecase.execute(ConfirmAnchorInput(workspace_id=body.workspace_id, anchor_url=body.anchor_url))
        return Response(status_code=200, body=data)


@injectable
class AnchorDeleteController(_MediaController):
    body_schema = AnchorDeleteBody

    def __init__(self, delete_anchor_usecase: DeleteAnchorUseCase) -> None:
        self.usecase = delete_anchor_usecase

    def handle(self, body: AnchorDeleteBody, params, query, account_id, _cookies=None) -> Response:
        data = self.usecase.execute(DeleteAnchorInput(workspace_id=body.workspace_id))
        return Response(status_code=200, body=data)
