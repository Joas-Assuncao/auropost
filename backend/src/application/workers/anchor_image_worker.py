"""Worker assíncrono — descreve a âncora visual da marca via IA e atualiza o OnboardingProfile."""

from __future__ import annotations

import logging
import urllib.parse
import uuid
from typing import Any

from src.application.contracts.worker_handler import WorkerHandler
from src.infra.database.models.legacy.organization import OnboardingProfile
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable

logger = logging.getLogger(__name__)

_DESCRIBE_PROMPT = (
    "Analyze this social media post image and produce a concise visual reference brief "
    "of 250-400 characters. Cover: color palette (dominant colors and tones), "
    "composition style (top-down, centered, asymmetric, etc.), "
    "materials and textures (wood, ceramic, fabric, etc.), "
    "lighting quality (soft, dramatic, golden hour, etc.), "
    "typography style if present (serif, sans-serif, bold, minimal, etc.), "
    "and overall mood/aesthetic. "
    "Write as a photography brief, plain text only, no bullets or markdown."
)


def _validate_anchor_url(url: str) -> None:
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https":
        raise ValueError(f"anchor_url must use HTTPS: {url}")
    if not parsed.hostname or not parsed.hostname.endswith(".amazonaws.com"):
        raise ValueError(f"anchor_url host not allowed: {parsed.hostname}")
    if ".s3." not in parsed.hostname and ".s3-" not in parsed.hostname:
        raise ValueError(f"anchor_url host not allowed: {parsed.hostname}")


def _get_provider():
    from src.infra.gateways.ai.openai_provider import OpenAIProvider  # noqa: PLC0415
    return OpenAIProvider()


@injectable
class AnchorImageWorkerHandler(WorkerHandler):
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow

    def handle(self, payload: dict[str, Any]) -> None:
        workspace_id = uuid.UUID(payload["workspace_id"])
        anchor_url: str = payload["anchor_url"]

        try:
            _validate_anchor_url(anchor_url)
            provider = _get_provider()
            description = provider.describe_image(anchor_url, _DESCRIBE_PROMPT)
            description = description.strip()[:500]
        except Exception as exc:
            logger.error("Failed to describe anchor image for workspace %s: %s", workspace_id, exc)
            self._update_status(workspace_id, status="failed", description=None)
            return

        self._update_status(workspace_id, status="done", description=description)
        logger.info("Anchor image described for workspace %s", workspace_id)

    def _update_status(self, workspace_id: uuid.UUID, status: str, description: str | None) -> None:
        with self.uow as session:
            profile = (
                session.query(OnboardingProfile)
                .filter(OnboardingProfile.workspace_id == workspace_id)
                .first()
            )
            if not profile:
                logger.error("OnboardingProfile not found for workspace %s", workspace_id)
                return
            profile.anchor_status = status
            if description is not None:
                profile.anchor_description = description
