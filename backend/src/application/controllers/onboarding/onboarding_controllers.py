"""Controllers do domínio onboarding (todos privados; identificam o workspace pelo usuário do token)."""

from __future__ import annotations

from src.application.contracts.controller import Response, SyncController
from src.application.controllers.onboarding.schemas import (
    ContentParams,
    LogoUploadUrlBody,
    PersonaCreateBody,
    PersonaParams,
    PersonaUpdateBody,
    PlatformParams,
    Step1Body,
    Step2Body,
)
from src.application.usecases.onboarding.channel_usecases import (
    AdvanceStep4UseCase,
    BuildOnboardingConnectUrlUseCase,
    DisconnectChannelInput,
    DisconnectChannelUseCase,
    GetChannelsUseCase,
    OnboardingConnectUrlInput,
)
from src.application.usecases.onboarding.common import OnboardingActor
from src.application.usecases.onboarding.demo_usecases import (
    ApproveDemoContentUseCase,
    CompleteOnboardingUseCase,
    DemoContentActionInput,
    GenerateDemoUseCase,
    GetDemoContentUseCase,
    GetStep5StatusUseCase,
    RegenerateDemoContentUseCase,
)
from src.application.usecases.onboarding.persona_usecases import (
    AdvanceStep3UseCase,
    CreatePersonaInput,
    CreatePersonaUseCase,
    DeletePersonaUseCase,
    ListPersonasUseCase,
    PersonaActionInput,
    UpdatePersonaInput,
    UpdatePersonaUseCase,
)
from src.application.usecases.onboarding.status_and_step1_usecases import (
    CreateLogoUploadUrlInput,
    CreateLogoUploadUrlUseCase,
    GetOnboardingStatusUseCase,
    SaveStep1Input,
    SaveStep1UseCase,
)
from src.application.usecases.onboarding.step2_usecases import (
    GetStep2UseCase,
    SaveStep2Input,
    SaveStep2UseCase,
)
from src.kernel.di.injectable import injectable


class _OnboardingController(SyncController):
    requires_auth = True

    def actor(self, account_id: str | None) -> OnboardingActor:
        return OnboardingActor(account_id=account_id, email=self.request.email)


@injectable
class OnboardingStatusController(_OnboardingController):
    def __init__(self, get_onboarding_status_usecase: GetOnboardingStatusUseCase) -> None:
        self.usecase = get_onboarding_status_usecase

    def handle(self, body, params, query, account_id, _cookies=None) -> Response:
        return Response(status_code=200, body=self.usecase.execute(self.actor(account_id)))


@injectable
class SaveStep1Controller(_OnboardingController):
    body_schema = Step1Body

    def __init__(self, save_step1_usecase: SaveStep1UseCase) -> None:
        self.usecase = save_step1_usecase

    def handle(self, body: Step1Body, params, query, account_id, _cookies=None) -> Response:
        data = self.usecase.execute(
            SaveStep1Input(
                actor=self.actor(account_id),
                name=body.name,
                industry=body.industry,
                timezone=body.timezone,
                logo_url=body.logo_url,
                site_url=body.site_url,
                instagram_url=body.instagram_url,
            )
        )
        return Response(status_code=200, body=data)


@injectable
class LogoUploadUrlController(_OnboardingController):
    body_schema = LogoUploadUrlBody

    def __init__(self, create_logo_upload_url_usecase: CreateLogoUploadUrlUseCase) -> None:
        self.usecase = create_logo_upload_url_usecase

    def handle(self, body: LogoUploadUrlBody, params, query, account_id, _cookies=None) -> Response:
        data = self.usecase.execute(CreateLogoUploadUrlInput(workspace_id=body.workspace_id, content_type=body.content_type))
        return Response(status_code=200, body=data)


@injectable
class GetStep2Controller(_OnboardingController):
    def __init__(self, get_step2_usecase: GetStep2UseCase) -> None:
        self.usecase = get_step2_usecase

    def handle(self, body, params, query, account_id, _cookies=None) -> Response:
        return Response(status_code=200, body=self.usecase.execute(self.actor(account_id)))


@injectable
class SaveStep2Controller(_OnboardingController):
    body_schema = Step2Body

    def __init__(self, save_step2_usecase: SaveStep2UseCase) -> None:
        self.usecase = save_step2_usecase

    def handle(self, body: Step2Body, params, query, account_id, _cookies=None) -> Response:
        data = self.usecase.execute(SaveStep2Input(actor=self.actor(account_id), **body.model_dump()))
        return Response(status_code=200, body=data)


@injectable
class ListPersonasController(_OnboardingController):
    def __init__(self, list_personas_usecase: ListPersonasUseCase) -> None:
        self.usecase = list_personas_usecase

    def handle(self, body, params, query, account_id, _cookies=None) -> Response:
        return Response(status_code=200, body=self.usecase.execute(self.actor(account_id)))


@injectable
class CreatePersonaController(_OnboardingController):
    body_schema = PersonaCreateBody

    def __init__(self, create_persona_usecase: CreatePersonaUseCase) -> None:
        self.usecase = create_persona_usecase

    def handle(self, body: PersonaCreateBody, params, query, account_id, _cookies=None) -> Response:
        data = self.usecase.execute(CreatePersonaInput(actor=self.actor(account_id), **body.model_dump()))
        return Response(status_code=201, body=data)


@injectable
class UpdatePersonaController(_OnboardingController):
    params_schema = PersonaParams
    body_schema = PersonaUpdateBody

    def __init__(self, update_persona_usecase: UpdatePersonaUseCase) -> None:
        self.usecase = update_persona_usecase

    def handle(self, body: PersonaUpdateBody, params: PersonaParams, query, account_id, _cookies=None) -> Response:
        data = self.usecase.execute(
            UpdatePersonaInput(actor=self.actor(account_id), persona_id=params.persona_id, **body.model_dump())
        )
        return Response(status_code=200, body=data)


@injectable
class DeletePersonaController(_OnboardingController):
    params_schema = PersonaParams

    def __init__(self, delete_persona_usecase: DeletePersonaUseCase) -> None:
        self.usecase = delete_persona_usecase

    def handle(self, body, params: PersonaParams, query, account_id, _cookies=None) -> Response:
        self.usecase.execute(PersonaActionInput(actor=self.actor(account_id), persona_id=params.persona_id))
        return Response(status_code=204)


@injectable
class AdvanceStep3Controller(_OnboardingController):
    def __init__(self, advance_step3_usecase: AdvanceStep3UseCase) -> None:
        self.usecase = advance_step3_usecase

    def handle(self, body, params, query, account_id, _cookies=None) -> Response:
        return Response(status_code=200, body=self.usecase.execute(self.actor(account_id)))


@injectable
class GetChannelsController(_OnboardingController):
    def __init__(self, get_channels_usecase: GetChannelsUseCase) -> None:
        self.usecase = get_channels_usecase

    def handle(self, body, params, query, account_id, _cookies=None) -> Response:
        return Response(status_code=200, body=self.usecase.execute(self.actor(account_id)))


@injectable
class DisconnectChannelController(_OnboardingController):
    params_schema = PlatformParams

    def __init__(self, disconnect_channel_usecase: DisconnectChannelUseCase) -> None:
        self.usecase = disconnect_channel_usecase

    def handle(self, body, params: PlatformParams, query, account_id, _cookies=None) -> Response:
        self.usecase.execute(DisconnectChannelInput(actor=self.actor(account_id), platform=params.platform))
        return Response(status_code=204)


@injectable
class AdvanceStep4Controller(_OnboardingController):
    def __init__(self, advance_step4_usecase: AdvanceStep4UseCase) -> None:
        self.usecase = advance_step4_usecase

    def handle(self, body, params, query, account_id, _cookies=None) -> Response:
        return Response(status_code=200, body=self.usecase.execute(self.actor(account_id)))


@injectable
class OnboardingSocialConnectController(_OnboardingController):
    params_schema = PlatformParams

    def __init__(self, build_onboarding_connect_url_usecase: BuildOnboardingConnectUrlUseCase) -> None:
        self.usecase = build_onboarding_connect_url_usecase

    def handle(self, body, params: PlatformParams, query, account_id, _cookies=None) -> Response:
        data = self.usecase.execute(OnboardingConnectUrlInput(actor=self.actor(account_id), platform=params.platform))
        return Response(status_code=200, body=data)


@injectable
class GenerateDemoController(_OnboardingController):
    def __init__(self, generate_demo_usecase: GenerateDemoUseCase) -> None:
        self.usecase = generate_demo_usecase

    def handle(self, body, params, query, account_id, _cookies=None) -> Response:
        return Response(status_code=200, body=self.usecase.execute(self.actor(account_id)))


@injectable
class Step5StatusController(_OnboardingController):
    def __init__(self, get_step5_status_usecase: GetStep5StatusUseCase) -> None:
        self.usecase = get_step5_status_usecase

    def handle(self, body, params, query, account_id, _cookies=None) -> Response:
        return Response(status_code=200, body=self.usecase.execute(self.actor(account_id)))


@injectable
class DemoContentController(_OnboardingController):
    def __init__(self, get_demo_content_usecase: GetDemoContentUseCase) -> None:
        self.usecase = get_demo_content_usecase

    def handle(self, body, params, query, account_id, _cookies=None) -> Response:
        return Response(status_code=200, body=self.usecase.execute(self.actor(account_id)))


@injectable
class ApproveDemoContentController(_OnboardingController):
    params_schema = ContentParams

    def __init__(self, approve_demo_content_usecase: ApproveDemoContentUseCase) -> None:
        self.usecase = approve_demo_content_usecase

    def handle(self, body, params: ContentParams, query, account_id, _cookies=None) -> Response:
        data = self.usecase.execute(DemoContentActionInput(actor=self.actor(account_id), content_id=params.content_id))
        return Response(status_code=200, body=data)


@injectable
class RegenerateDemoContentController(_OnboardingController):
    params_schema = ContentParams

    def __init__(self, regenerate_demo_content_usecase: RegenerateDemoContentUseCase) -> None:
        self.usecase = regenerate_demo_content_usecase

    def handle(self, body, params: ContentParams, query, account_id, _cookies=None) -> Response:
        data = self.usecase.execute(DemoContentActionInput(actor=self.actor(account_id), content_id=params.content_id))
        return Response(status_code=200, body=data)


@injectable
class CompleteOnboardingController(_OnboardingController):
    def __init__(self, complete_onboarding_usecase: CompleteOnboardingUseCase) -> None:
        self.usecase = complete_onboarding_usecase

    def handle(self, body, params, query, account_id, _cookies=None) -> Response:
        return Response(status_code=200, body=self.usecase.execute(self.actor(account_id)))
