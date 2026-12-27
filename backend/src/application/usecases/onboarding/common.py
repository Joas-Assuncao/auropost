"""Tipos e helpers compartilhados pelos usecases de onboarding."""

from __future__ import annotations

import logging
from dataclasses import dataclass

from src.application.services.onboarding_workspace import resolve_onboarding_workspace
from src.infra.database.models.legacy.organization import Workspace
from src.infra.database.repositories.onboarding_repository import OnboardingRepository

logger = logging.getLogger(__name__)


@dataclass
class OnboardingActor:
    account_id: str | None
    email: str | None


def workspace_for(repo: OnboardingRepository, actor: OnboardingActor) -> Workspace:
    return resolve_onboarding_workspace(repo, actor.account_id, actor.email)


def log_step_complete(step: int, workspace_id) -> None:
    logger.info('{"event": "onboarding_step_complete", "step": %d, "workspace_id": "%s"}', step, workspace_id)


def step_response(workspace: Workspace) -> dict:
    return {"workspace_id": str(workspace.id), "onboarding_step": workspace.onboarding_step}
