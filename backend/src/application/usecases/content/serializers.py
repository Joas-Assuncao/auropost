"""Serializadores das respostas de content (contratos do legacy)."""

from __future__ import annotations

from src.application.services.content.formats import spec_for
from src.application.services.content.schemas import cover_fields


def enum_value(value) -> str:
    return str(getattr(value, "value", value))


def iso(value) -> str | None:
    return value.isoformat() if value else None


def thumbnail_url(content) -> str | None:
    images = list(content.images or [])
    selected = next((img for img in images if img.selected), None)
    if selected is None and images:
        selected = images[0]
    return selected.image_url if selected else None


def content_list_item(content) -> dict:
    return {
        "id": str(content.id),
        "title": content.title,
        "caption_preview": content.caption[:120] if content.caption else "",
        "status": enum_value(content.status),
        "thumbnail_url": thumbnail_url(content),
        "created_at": iso(content.created_at),
        **cover_fields(content),
    }


def content_detail(content, similar: list) -> dict:
    return {
        "id": str(content.id),
        "workspace_id": str(content.workspace_id),
        "status": enum_value(content.status),
        "title": content.title,
        "caption": content.caption,
        "slide_count": content.slide_count,
        "body": content.body,
        "doc_metadata": content.doc_metadata,
        "failure_code": content.failure_code,
        "user_prompt": content.user_prompt,
        "images": [
            {
                "id": str(img.id),
                "image_url": img.image_url,
                "model": img.model,
                "selected": img.selected,
                "slide_index": img.slide_index,
                "slide_text": img.slide_text,
            }
            for img in sorted(content.images, key=lambda img: img.slide_index)
        ],
        "similar_contents": [
            {
                "id": str(s.id),
                "title": s.title,
                "created_at": iso(s.created_at),
                "thumbnail_url": s.thumbnail_url,
                "distance": s.distance,
                "content_type": s.content_type,
                "medium": spec_for(s.content_type).medium.value,
            }
            for s in similar
        ],
        "created_at": iso(content.created_at),
        "updated_at": iso(content.updated_at),
        **cover_fields(content),
    }
