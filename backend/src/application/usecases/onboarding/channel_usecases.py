"""Step 4 — canais sociais (status, disconnect, avanço) e URL de conexão no fluxo de onboarding."""

from __future__ import annotations

from dataclasses import dataclass

from src.application.errors.application.resource_not_found import ResourceNotFound
from src.application.usecases.onboarding.common import (
    OnboardingActor,
    log_step_complete,
    step_response,
    workspace_for,
)
from src.application.usecases.social.build_connect_url_usecase import (
    BuildConnectUrlInput,
    BuildConnectUrlUseCase,
)
from src.infra.database.repositories.onboarding_repository import OnboardingRepository
from src.infra.database.uow.unit_of_work import UnitOfWork
from src.kernel.di.injectable import injectable

ALL_PLATFORMS = ["instagram", "facebook", "linkedin", "x", "tiktok"]
ONBOARDING_RETURN_PATH = "/onboarding?step=4"


@injectable
class GetChannelsUseCase:
    def __init__(self, onboarding_repository: OnboardingRepository, uow: UnitOfWork) -> None:
        self.repo = onboarding_repository
        self.uow = uow

    def execute(self, actor: OnboardingActor) -> dict:
        with self.uow:
            workspace = workspace_for(self.repo, actor)
            connected = {a.platform: a for a in self.repo.list_social_accounts(workspace.id)}
            return {
                "channels": [
                    {
                        "platform": platform,
                        "connected": platform in connected,
                        "username": connected[platform].username if platform in connected else None,
                        "connected_at": (
                            connected[platform].connected_at.isoformat()
                            if platform in connected and connected[platform].connected_at
                            else None
                        ),
                    }
                    for platform in ALL_PLATFORMS
                ]
            }


@dataclass
class DisconnectChannelInput:
    actor: OnboardingActor
    platform: str


@injectable
class DisconnectChannelUseCase:
    def __init__(self, onboarding_repository: OnboardingRepository, uow: UnitOfWork) -> None:
        self.repo = onboarding_repository
        self.uow = uow

    def execute(self, input: DisconnectChannelInput) -> None:
        with self.uow:
            workspace = workspace_for(self.repo, input.actor)
            if not self.repo.disconnect_social_account(workspace.id, input.platform):
                raise ResourceNotFound("Channel not connected")


@injectable
class AdvanceStep4UseCase:
    def __init__(self, onboarding_repository: OnboardingRepository, uow: UnitOfWork) -> None:
        self.repo = onboarding_repository
        self.uow = uow

    def execute(self, actor: OnboardingActor) -> dict:
        with self.uow:
            workspace = workspace_for(self.repo, actor)
            if workspace.onboarding_step <= 4:
                workspace.onboarding_step = 5
            result = step_response(workspace)
        log_step_complete(4, result["workspace_id"])
        return result


@dataclass
class OnboardingConnectUrlInput:
    actor: OnboardingActor
    platform: str


@injectable
class BuildOnboardingConnectUrlUseCase:
    """`GET /social/{platform}/connect`: mesmo fluxo OAuth de integrações, voltando para o step 4."""

    def __init__(
        self,
        onboarding_repository: OnboardingRepository,
        uow: UnitOfWork,
        build_connect_url_usecase: BuildConnectUrlUseCase,
    ) -> None:
        self.repo = onboarding_repository
        self.uow = uow
        self.connect = build_connect_url_usecase

    def execute(self, input: OnboardingConnectUrlInput) -> dict:
        with self.uow:
            workspace_id = str(workspace_for(self.repo, input.actor).id)
        url = self.connect.execute(
            BuildConnectUrlInput(
                workspace_id=workspace_id,
                platform=input.platform,
                account_id=input.actor.account_id,
                return_path=ONBOARDING_RETURN_PATH,
            )
        )
        return {"platform": input.platform, "authorization_url": url}
