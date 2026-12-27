"""Step 5 — peças demo (generate/status/content/approve/regenerate) e conclusão do onboarding."""

from __future__ import annotations

import logging
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime

from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.services.quota import TRIAL_POST_QUOTA
from src.application.services.trial import start_auto_trial
from src.application.usecases.onboarding.common import (
    OnboardingActor,
    log_step_complete,
    step_response,
    workspace_for,
)
from src.infra.database.models.legacy.organization import DemoContent, OnboardingProfile
from src.infra.database.repositories.billing_plan_repository import (
    BillingPlanRepository,
)
from src.infra.database.repositories.onboarding_repository import OnboardingRepository
from src.infra.database.repositories.social_account_repository import (
    SocialAccountRepository,
)
from src.infra.database.repositories.subscription_repository import (
    SubscriptionRepository,
)
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.infra.gateways.jobs.base import WorkerKey
from src.kernel.di.injectable import injectable

logger = logging.getLogger(__name__)

DEMO_CONTENT_TYPES = ("feed", "story", "copy")
_PROFILE_FIELDS = ("voice_tones", "color_palette", "visual_style", "approved_vocabulary", "forbidden_terms", "positioning")
_MAX_ONBOARDING_SCORE = 35
_PUBLISHABLE_PLATFORMS = ("instagram", "linkedin")


def profile_to_dict(profile: OnboardingProfile | None) -> dict:
    if profile is None:
        return {}
    return {
        "positioning": (profile.positioning or "").strip(),
        "voice_tones": profile.voice_tones or [],
        "visual_style": (profile.visual_style or "").strip(),
        "approved_vocabulary": profile.approved_vocabulary or [],
        "forbidden_terms": profile.forbidden_terms or [],
    }


def compute_brand_voice_score(profile: OnboardingProfile | None) -> int:
    """Campos preenchidos / total * 100, limitado a 35 durante o onboarding."""
    if profile is None:
        return 0
    filled = sum(1 for name in _PROFILE_FIELDS if getattr(profile, name, None) not in (None, [], ""))
    return min(int(filled / len(_PROFILE_FIELDS) * 100), _MAX_ONBOARDING_SCORE)


def _generate(brand_name: str, profile: OnboardingProfile | None) -> dict[str, str]:
    from src.infra.services.demo_generator import generate_demo_content  # noqa: PLC0415

    return generate_demo_content(brand_name, profile_to_dict(profile))


def _parse_content_id(content_id: str) -> uuid.UUID:
    try:
        return uuid.UUID(content_id)
    except ValueError as exc:
        raise ResourceNotFound("Content not found") from exc


@injectable
class GenerateDemoUseCase:
    """Trava a linha do workspace para serializar chamadas concorrentes (evita 6 peças duplicadas)."""

    def __init__(self, onboarding_repository: OnboardingRepository, uow: UnitOfWork) -> None:
        self.repo = onboarding_repository
        self.uow = uow

    def execute(self, actor: OnboardingActor) -> dict:
        with self.uow:
            workspace = workspace_for(self.repo, actor)
            self.repo.lock_workspace(workspace.id)
            self.repo.delete_demo_contents(workspace.id)
            generated = _generate(workspace.name, self.repo.get_profile(workspace.id))
            for content_type in DEMO_CONTENT_TYPES:
                self.repo.add_demo_content(
                    DemoContent(
                        workspace_id=workspace.id,
                        content_type=content_type,
                        body=generated[content_type],
                        status="draft",
                        version=1,
                    )
                )
            return {"workspace_id": str(workspace.id), "generation_queued": True}


@injectable
class GetStep5StatusUseCase:
    def __init__(self, onboarding_repository: OnboardingRepository, uow: UnitOfWork) -> None:
        self.repo = onboarding_repository
        self.uow = uow

    def execute(self, actor: OnboardingActor) -> dict:
        with self.uow:
            workspace = workspace_for(self.repo, actor)
            pieces = self.repo.list_demo_contents(workspace.id)
            profile = self.repo.get_profile(workspace.id)
            pieces_ready = len(pieces) >= len(DEMO_CONTENT_TYPES) and all(p.body for p in pieces)
            return {
                "generation_status": "done" if pieces_ready else ("running" if pieces else "pending"),
                "brand_voice_score": compute_brand_voice_score(profile),
                "pieces_ready": pieces_ready,
            }


@injectable
class GetDemoContentUseCase:
    def __init__(self, onboarding_repository: OnboardingRepository, uow: UnitOfWork) -> None:
        self.repo = onboarding_repository
        self.uow = uow

    def execute(self, actor: OnboardingActor) -> dict:
        with self.uow:
            workspace = workspace_for(self.repo, actor)
            return {
                "pieces": [
                    {
                        "id": str(p.id),
                        "content_type": p.content_type,
                        "body": p.body,
                        "status": p.status,
                        "version": p.version,
                    }
                    for p in self.repo.list_demo_contents(workspace.id)
                ]
            }


@dataclass
class DemoContentActionInput:
    actor: OnboardingActor
    content_id: str


@injectable
class ApproveDemoContentUseCase:
    def __init__(self, onboarding_repository: OnboardingRepository, uow: UnitOfWork) -> None:
        self.repo = onboarding_repository
        self.uow = uow

    def execute(self, input: DemoContentActionInput) -> dict:
        content_id = _parse_content_id(input.content_id)
        with self.uow:
            workspace = workspace_for(self.repo, input.actor)
            content = self.repo.find_demo_content(workspace.id, content_id)
            if content is None:
                raise ResourceNotFound("Content not found")
            content.status = "approved"
            return {"id": str(content.id), "status": "approved"}


@injectable
class RegenerateDemoContentUseCase:
    def __init__(self, onboarding_repository: OnboardingRepository, uow: UnitOfWork) -> None:
        self.repo = onboarding_repository
        self.uow = uow

    def execute(self, input: DemoContentActionInput) -> dict:
        content_id = _parse_content_id(input.content_id)
        with self.uow:
            workspace = workspace_for(self.repo, input.actor)
            content = self.repo.find_demo_content(workspace.id, content_id)
            if content is None:
                raise ResourceNotFound("Content not found")
            content.status = "draft"
            content.version += 1
            content.body = _generate(workspace.name, self.repo.get_profile(workspace.id))[content.content_type]
            return {"id": str(content.id), "version": content.version, "status": "draft"}


@injectable
class CompleteOnboardingUseCase:
    """Na primeira conclusão marca `onboarding_completed_at`, inicia o trial automático
    (sem cartão) da organização e despacha o plano editorial."""

    def __init__(
        self,
        onboarding_repository: OnboardingRepository,
        billing_plan_repository: BillingPlanRepository,
        subscription_repository: SubscriptionRepository,
        social_account_repository: SocialAccountRepository,
        uow: UnitOfWork,
    ) -> None:
        self.repo = onboarding_repository
        self.billing_plan_repository = billing_plan_repository
        self.subscription_repository = subscription_repository
        self.social_account_repository = social_account_repository
        self.uow = uow

    def execute(self, actor: OnboardingActor) -> dict:
        trial_end: datetime | None = None
        has_publishable_account = False
        with self.uow:
            workspace = workspace_for(self.repo, actor)
            first_completion = workspace.onboarding_completed_at is None
            workspace.onboarding_step = 6
            if first_completion:
                workspace.onboarding_completed_at = datetime.now(UTC)
            result = step_response(workspace)

            if first_completion:
                trial_end = self._start_auto_trial(workspace.organization_id, actor.email)
                has_publishable_account = any(
                    acc.platform in _PUBLISHABLE_PLATFORMS
                    for acc in self.social_account_repository.list_active(workspace.id)
                )

        if first_completion:
            if has_publishable_account:
                from src.infra.gateways.jobs.factory import (
                    get_worker_dispatcher,  # noqa: PLC0415
                )

                get_worker_dispatcher().dispatch(WorkerKey.editorial_plan, {"workspace_id": result["workspace_id"]})
            else:
                self._send_connect_social_reminder(result["workspace_id"], workspace.name, actor.email)
        log_step_complete(5, result["workspace_id"])
        if trial_end:
            result["trial"] = {"trial_end": trial_end.date().isoformat(), "post_quota": TRIAL_POST_QUOTA}
        return result

    def _send_connect_social_reminder(self, workspace_id: str, workspace_name: str, email: str | None) -> None:
        """Sem rede social conectada, o planejamento editorial só é gerado quando o
        usuário conectar (ConnectCallbackUseCase já despacha o worker nesse momento).
        Best-effort: falha aqui não impede a conclusão do onboarding."""
        if not email:
            return
        try:
            import os  # noqa: PLC0415

            from src.infra.gateways.email.sender import (  # noqa: PLC0415
                send_connect_social_reminder,
            )

            frontend_url = os.environ.get("FRONTEND_URL", "https://app.auropost.com")
            send_connect_social_reminder(
                to_email=email,
                workspace_name=workspace_name,
                integrations_url=f"{frontend_url}/workspaces/{workspace_id}/integrations",
            )
        except Exception:
            logger.exception("Failed to send connect-social reminder for workspace %s", workspace_id)

    def _start_auto_trial(self, organization_id: uuid.UUID, email: str | None) -> datetime | None:
        return start_auto_trial(
            self.repo.session,
            self.subscription_repository,
            self.billing_plan_repository,
            organization_id,
            email,
        )
