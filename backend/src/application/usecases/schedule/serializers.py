"""Serializadores compartilhados das respostas de schedule (contratos do legacy)."""

from __future__ import annotations

from src.application.services.content.schemas import cover_fields


def enum_value(value) -> str:
    return str(getattr(value, "value", value))


def publication_to_dict(publication) -> dict:
    return {
        "id": str(publication.id),
        "content_id": str(publication.content_id),
        "platform": publication.platform,
        "scheduled_at": publication.scheduled_at.isoformat() if publication.scheduled_at else None,
        "published_at": publication.published_at.isoformat() if publication.published_at else None,
        "status": enum_value(publication.status),
    }


def selected_image_url(content) -> str | None:
    images = list(content.images or [])
    selected = next((img for img in images if img.selected), None)
    if selected is None and images:
        selected = images[0]
    return selected.image_url if selected else None


def cover(content) -> dict[str, str]:
    return cover_fields(content)
