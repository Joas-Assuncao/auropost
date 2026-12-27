"""Campos de capa de mídia (`content_type` + `medium`) compartilhados entre respostas.

`medium` é derivado de `src.application.services.content.formats.spec_for` — nunca armazenado. Mantém `formats.py`
como única fonte de verdade sobre qual formato é textual/visual/híbrido.
"""
from __future__ import annotations

from typing import Any

from pydantic import BaseModel

from src.application.services.content.formats import spec_for


class MediaCoverMixin(BaseModel):
    content_type: str
    medium: str


def cover_fields(content: Any) -> dict[str, str]:
    return {
        "content_type": content.content_type,
        "medium": spec_for(content.content_type).medium.value,
    }
