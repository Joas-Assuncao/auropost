"""Matriz de capacidades por ContentType.

Fonte única de verdade sobre o que cada formato de conteúdo suporta —
elimina `if content_type == ...` espalhado pelo pipeline de geração e
publicação. Novos formatos (blog, e-mail, vídeo) só precisam de uma
entrada nova aqui.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from src.infra.database.models.legacy.content import ContentMedium, ContentType


@dataclass(frozen=True)
class FormatSpec:
    medium: ContentMedium
    needs_images: bool
    publishable_platforms: frozenset[str] = field(default_factory=frozenset)
    exportable: bool = False
    max_body_chars: int | None = None


FORMAT_SPECS: dict[str, FormatSpec] = {
    ContentType.single: FormatSpec(
        medium=ContentMedium.visual,
        needs_images=True,
        publishable_platforms=frozenset({"instagram", "facebook", "linkedin"}),
        exportable=False,
    ),
    ContentType.carousel: FormatSpec(
        medium=ContentMedium.visual,
        needs_images=True,
        publishable_platforms=frozenset({"instagram", "facebook", "linkedin"}),
        exportable=False,
    ),
    ContentType.blog_article: FormatSpec(
        medium=ContentMedium.textual,
        needs_images=False,
        publishable_platforms=frozenset(),
        exportable=True,
    ),
    ContentType.email_campaign: FormatSpec(
        medium=ContentMedium.hybrid,
        needs_images=False,
        publishable_platforms=frozenset(),
        exportable=True,
    ),
    ContentType.video_script: FormatSpec(
        medium=ContentMedium.hybrid,
        needs_images=False,
        publishable_platforms=frozenset(),
        exportable=True,
    ),
}


def spec_for(content_type: str) -> FormatSpec:
    try:
        return FORMAT_SPECS[content_type]
    except KeyError as exc:
        raise ValueError(f"Unknown content_type: {content_type}") from exc


def is_textual(content_type: str) -> bool:
    return spec_for(content_type).medium == ContentMedium.textual


def needs_images(content_type: str) -> bool:
    return spec_for(content_type).needs_images


def can_publish_to(content_type: str, platform: str) -> bool:
    return platform in spec_for(content_type).publishable_platforms


def is_exportable(content_type: str) -> bool:
    return spec_for(content_type).exportable
