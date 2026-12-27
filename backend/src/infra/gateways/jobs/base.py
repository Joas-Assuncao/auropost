"""Ports de despacho de trabalho entre Lambdas (§21: ABC + adapter + factory).

`worker_key`/`function_key` são nomes lógicos neutros (nunca ARN ou nome de
vendor); o adapter resolve o alvo físico via env var.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from enum import StrEnum
from typing import Any


class WorkerKey(StrEnum):
    analysis = "analysis"
    anchor_image = "anchor_image"
    approval_reminder = "approval_reminder"
    content_generate = "content_generate"
    content_generate_images = "content_generate_images"
    content_publish_instagram = "content_publish_instagram"
    content_publish_linkedin = "content_publish_linkedin"
    editorial_plan = "editorial_plan"
    external_posts_sync = "external_posts_sync"
    insights_collect = "insights_collect"
    logo_describe = "logo_describe"


class FunctionKey(StrEnum):
    image_adapter = "image_adapter"


class WorkerDispatcherPort(ABC):
    """Fan-out assíncrono (fire-and-forget). Nunca levanta: loga e devolve False."""

    @abstractmethod
    def dispatch(self, worker_key: str, payload: dict[str, Any]) -> bool: ...


class FunctionInvokerPort(ABC):
    """Invocação síncrona com retorno de payload."""

    @abstractmethod
    def invoke_sync(self, function_key: str, payload: dict[str, Any]) -> dict[str, Any]: ...
