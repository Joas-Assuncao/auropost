from __future__ import annotations

from pydantic import BaseModel


class PortalSessionBody(BaseModel):
    return_url: str
