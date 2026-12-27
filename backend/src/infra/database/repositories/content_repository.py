"""ContentRepository — Content, ContentImage, ContentImageVariant, ContentVersion."""

from __future__ import annotations

import uuid

from sqlalchemy import func
from sqlalchemy.orm import Query, Session, selectinload

from src.application.contracts.repository import Repository
from src.infra.database.models.legacy.content import (
    Content,
    ContentImage,
    ContentImageVariant,
    ContentPublication,
    ContentStatus,
    ContentVersion,
    PublicationStatus,
)
from src.kernel.di.injectable import injectable

_ACTIVE_PUBLICATION_STATUSES = [
    PublicationStatus.scheduled,
    PublicationStatus.publishing,
    PublicationStatus.published,
]


@injectable
class ContentRepository(Repository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def find_by_id(self, content_id: uuid.UUID, *, with_images: bool = False) -> Content | None:
        query = self.session.query(Content)
        if with_images:
            query = query.options(selectinload(Content.images))
        return query.filter(Content.id == content_id).first()

    def find_active(self, content_id: uuid.UUID) -> Content | None:
        return (
            self.session.query(Content)
            .filter(Content.id == content_id, Content.deleted_at.is_(None))
            .first()
        )

    def add(self, content: Content) -> Content:
        self.session.add(content)
        self.session.flush()
        return content

    def flush(self) -> None:
        self.session.flush()

    def refresh(self, content: Content) -> Content:
        self.session.flush()
        self.session.refresh(content)
        return content

    def list_query_for_workspace(self, workspace_id: uuid.UUID) -> Query:
        return (
            self.session.query(Content)
            .options(selectinload(Content.images))
            .filter(
                Content.workspace_id == workspace_id,
                Content.deleted_at.is_(None),
                Content.status != ContentStatus.archived,
            )
            .order_by(Content.created_at.desc(), Content.id.desc())
        )

    def has_active_publication(self, content_id: uuid.UUID) -> bool:
        return (
            self.session.query(ContentPublication)
            .filter(
                ContentPublication.content_id == content_id,
                ContentPublication.status.in_(_ACTIVE_PUBLICATION_STATUSES),
            )
            .first()
            is not None
        )

    def next_version_number(self, content_id: uuid.UUID) -> int:
        current = (
            self.session.query(func.coalesce(func.max(ContentVersion.version), 0))
            .filter(ContentVersion.content_id == content_id)
            .scalar()
            or 0
        )
        return current + 1

    def add_version(self, content: Content, version: int) -> None:
        self.session.add(
            ContentVersion(content_id=content.id, title=content.title, caption=content.caption, version=version)
        )

    def images_for_content(self, content_id: uuid.UUID) -> list[ContentImage]:
        return self.session.query(ContentImage).filter(ContentImage.content_id == content_id).all()

    def delete_images(self, content_id: uuid.UUID) -> None:
        self.session.query(ContentImage).filter(ContentImage.content_id == content_id).delete(
            synchronize_session=False
        )

    def find_image(self, content_image_id: uuid.UUID) -> ContentImage | None:
        return self.session.query(ContentImage).filter(ContentImage.id == content_image_id).first()

    def find_variant(self, content_image_id: uuid.UUID, platform: str) -> ContentImageVariant | None:
        return (
            self.session.query(ContentImageVariant)
            .filter(
                ContentImageVariant.content_image_id == content_image_id,
                ContentImageVariant.platform == platform,
            )
            .first()
        )

    def replace_variant(
        self,
        content_image_id: uuid.UUID,
        platform: str,
        image_url: str,
        method: str,
        crop_box: dict | None,
        model: str | None = None,
    ) -> ContentImageVariant:
        self.session.query(ContentImageVariant).filter(
            ContentImageVariant.content_image_id == content_image_id,
            ContentImageVariant.platform == platform,
        ).delete(synchronize_session=False)
        variant = ContentImageVariant(
            id=uuid.uuid4(),
            content_image_id=content_image_id,
            platform=platform,
            image_url=image_url,
            method=method,
            crop_box=crop_box,
            model=model,
        )
        self.session.add(variant)
        return variant
