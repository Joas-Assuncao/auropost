"""Worker assíncrono — descreve o logo da marca via IA e atualiza o OnboardingProfile."""

from __future__ import annotations

import logging
import uuid
from typing import Any

from src.application.contracts.worker_handler import WorkerHandler
from src.infra.database.models.legacy.organization import OnboardingProfile
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable

logger = logging.getLogger(__name__)

_DESCRIBE_PROMPT = (
    "Analyze this brand logo image and produce a concise visual description "
    "of 150-300 characters for use in AI image generation prompts. Cover: "
    "main shape or icon (e.g. robot, crown, leaf, abstract mark), "
    "dominant colors and tones, "
    "typography style if present (serif, sans-serif, bold, script), "
    "overall style (flat, gradient, vintage, minimalist, geometric), "
    "and any mascot or character. "
    "Write as a compact visual brief, plain text only, no bullets or markdown. "
    "Example: 'purple rounded robot mascot with gradient fill, white wordmark in bold sans-serif below, flat modern style.'"
)


def _get_provider():
    from src.infra.gateways.ai.openai_provider import OpenAIProvider  # noqa: PLC0415
    return OpenAIProvider()


@injectable
class LogoDescribeWorkerHandler(WorkerHandler):
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow

    def handle(self, payload: dict[str, Any]) -> None:
        workspace_id = uuid.UUID(payload["workspace_id"])
        logo_url: str = payload["logo_url"]

        try:
            provider = _get_provider()
            description = provider.describe_image(logo_url, _DESCRIBE_PROMPT)
            description = description.strip()[:400]
        except Exception as exc:
            logger.error("Failed to describe logo for workspace %s: %s", workspace_id, exc)
            self._update_status(workspace_id, status="failed", description=None)
            return

        self._update_status(workspace_id, status="done", description=description)
        logger.info("Logo described for workspace %s", workspace_id)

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
            profile.logo_status = status
            if description is not None:
                profile.logo_description = description
