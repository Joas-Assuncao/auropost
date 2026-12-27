from __future__ import annotations

from pydantic import BaseModel


class AnchorUploadUrlBody(BaseModel):
    workspace_id: str
    content_type: str


class AnchorConfirmBody(BaseModel):
    workspace_id: str
    anchor_url: str


class AnchorDeleteBody(BaseModel):
    workspace_id: str
