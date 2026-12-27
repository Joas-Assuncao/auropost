"""Leitura de conteúdo — get (com similares), list paginada, catálogo de modelos de imagem, export."""

from __future__ import annotations

import re
import uuid
from dataclasses import dataclass

from src.application.errors.application.coded_error import CodedError
from src.application.errors.application.conflict import Conflict
from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.errors.application.unprocessable import Unprocessable
from src.application.errors.error_code import ErrorCode
from src.application.services.authorization import (
    assert_workspace_access,
    require_user_id,
)
from src.application.services.content.export import export_content
from src.application.services.content.formats import is_exportable
from src.application.usecases.content.serializers import (
    content_detail,
    content_list_item,
)
from src.infra.database.models.legacy.content import Content, ContentType
from src.infra.database.pagination import CursorParams, apply_cursor_to_query
from src.infra.database.queries.content_similarity import find_similar_contents
from src.infra.database.repositories.content_repository import ContentRepository
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.infra.gateways.image.catalog import IMAGE_MODEL_CATALOG
from src.kernel.di.injectable import injectable
from src.shared.config.internal_admins import is_internal_admin

EXPORT_FORMATS = ("md", "txt", "html")


@dataclass
class GetContentInput:
    content_id: str
    account_id: str


@injectable
class GetContentUseCase:
    def __init__(self, content_repository: ContentRepository, uow: UnitOfWork) -> None:
        self.repo = content_repository
        self.uow = uow

    def execute(self, input: GetContentInput) -> dict:
        user_id = require_user_id(input.account_id)
        with self.uow as session:
            content = self.repo.find_by_id(uuid.UUID(input.content_id), with_images=True)
            if content is None:
                raise ResourceNotFound("Content not found")
            assert_workspace_access(session, content.workspace_id, user_id)
            similar = (
                find_similar_contents(session, content.workspace_id, content.concept_embedding, content.id)
                if content.concept_embedding
                else []
            )
            return content_detail(content, similar)


@dataclass
class ListContentsInput:
    workspace_id: str
    account_id: str
    limit: int = 50
    cursor: str | None = None


@injectable
class ListContentsUseCase:
    def __init__(self, content_repository: ContentRepository, uow: UnitOfWork) -> None:
        self.repo = content_repository
        self.uow = uow

    def execute(self, input: ListContentsInput) -> dict:
        user_id = require_user_id(input.account_id)
        workspace_id = uuid.UUID(input.workspace_id)
        with self.uow as session:
            assert_workspace_access(session, workspace_id, user_id)
            params = CursorParams(limit=input.limit, cursor=input.cursor)
            contents, next_cursor, has_more = apply_cursor_to_query(
                self.repo.list_query_for_workspace(workspace_id), Content, params
            )
            return {
                "items": [content_list_item(c) for c in contents],
                "next_cursor": next_cursor,
                "has_more": has_more,
            }


@dataclass
class ListImageModelsInput:
    email: str | None


@injectable
class ListImageModelsUseCase:
    def execute(self, input: ListImageModelsInput) -> dict:
        if not is_internal_admin(input.email):
            raise CodedError(403, ErrorCode.IMAGE_MODEL_FORBIDDEN, "Only internal admins can view the image model catalog")
        return {
            "options": [
                {"id": o.id, "provider": o.provider, "label": o.label, "supports_reference": o.supports_reference}
                for o in IMAGE_MODEL_CATALOG
            ]
        }


@dataclass
class ExportContentInput:
    content_id: str
    account_id: str
    format: str


@dataclass
class ExportedContent:
    text: str
    mime_type: str
    filename: str


def _sanitize_filename(value: str | None) -> str:
    return re.sub(r"[^a-zA-Z0-9\-_]", "", value)[:100] if value else ""


@injectable
class ExportContentUseCase:
    def __init__(self, content_repository: ContentRepository, uow: UnitOfWork) -> None:
        self.repo = content_repository
        self.uow = uow

    def execute(self, input: ExportContentInput) -> ExportedContent:
        if input.format not in EXPORT_FORMATS:
            raise Unprocessable(f"format must be one of {EXPORT_FORMATS}")
        user_id = require_user_id(input.account_id)
        content_id = uuid.UUID(input.content_id)
        with self.uow as session:
            content = self.repo.find_by_id(content_id)
            if content is None:
                raise ResourceNotFound("content not found")
            assert_workspace_access(session, content.workspace_id, user_id)
            if not is_exportable(content.content_type):
                raise Unprocessable(f"content_type '{content.content_type}' is not exportable")
            if not content.body:
                raise Conflict("content has no body to export")
            content_type, title, body = content.content_type, content.title, content.body
            doc_metadata = content.doc_metadata or {}

        # E-mail HTML é pré-renderizado no worker e persistido em doc_metadata: o usuário baixa o que viu.
        if content_type == ContentType.email_campaign and input.format == "html" and doc_metadata.get("html"):
            text, mime_type = doc_metadata["html"], "text/html; charset=utf-8"
        else:
            text, mime_type = export_content(input.format, title, body)

        filename = f"{_sanitize_filename(doc_metadata.get('slug')) or content_id}.{input.format}"
        return ExportedContent(text=text, mime_type=mime_type, filename=filename)
