"""api.py — Lambda única do domínio onboarding.

Routes:
  GET    /onboarding/status
  PUT    /onboarding/step/1
  POST   /media/logo-upload-url
  GET    /onboarding/step/2
  PUT    /onboarding/step/2
  GET    /onboarding/step/3/personas
  POST   /onboarding/step/3/personas
  PUT    /onboarding/step/3/personas/{persona_id}
  DELETE /onboarding/step/3/personas/{persona_id}
  PUT    /onboarding/step/3
  GET    /onboarding/step/4/channels
  DELETE /onboarding/step/4/channels/{platform}
  PUT    /onboarding/step/4
  GET    /social/{platform}/connect     (mesmo fluxo OAuth de integrações, volta para o step 4)
  GET    /social/{platform}/callback    (mesmo controller do callback de integrações)
  POST   /onboarding/step/5/generate
  GET    /onboarding/step/5/status
  GET    /onboarding/step/5/content
  PUT    /onboarding/step/5/content/{content_id}/approve
  POST   /onboarding/step/5/content/{content_id}/regenerate
  PUT    /onboarding/step/5/complete
"""

from __future__ import annotations

import src.application.controllers.onboarding.onboarding_controllers  # noqa: F401
import src.application.controllers.social.connection_controllers  # noqa: F401
import src.application.usecases.onboarding.channel_usecases  # noqa: F401
import src.application.usecases.onboarding.demo_usecases  # noqa: F401
import src.application.usecases.onboarding.persona_usecases  # noqa: F401
import src.application.usecases.onboarding.status_and_step1_usecases  # noqa: F401
import src.application.usecases.onboarding.step2_usecases  # noqa: F401
import src.application.usecases.social.build_connect_url_usecase  # noqa: F401
import src.application.usecases.social.connect_callback_usecase  # noqa: F401
import src.infra.database.repositories.onboarding_repository  # noqa: F401
import src.infra.database.repositories.social_account_repository  # noqa: F401
import src.infra.database.uow.unit_of_work  # noqa: F401
import src.shared.config.app_config  # noqa: F401
from src.application.controllers.onboarding.onboarding_controllers import (
    AdvanceStep3Controller,
    AdvanceStep4Controller,
    ApproveDemoContentController,
    CompleteOnboardingController,
    CreatePersonaController,
    DeletePersonaController,
    DemoContentController,
    DisconnectChannelController,
    GenerateDemoController,
    GetChannelsController,
    GetStep2Controller,
    ListPersonasController,
    LogoUploadUrlController,
    OnboardingSocialConnectController,
    OnboardingStatusController,
    RegenerateDemoContentController,
    SaveStep1Controller,
    SaveStep2Controller,
    Step5StatusController,
    UpdatePersonaController,
)
from src.application.controllers.social.connection_controllers import (
    SocialConnectCallbackController,
)
from src.infra.database.session import init_session_factory
from src.main.adapters.lambda_router_adapter import Route, lambda_router_adapter
from src.shared.config.env import DATABASE_URL

init_session_factory(DATABASE_URL)

ROUTES = [
    Route("GET", "/onboarding/status", OnboardingStatusController),
    Route("PUT", "/onboarding/step/1", SaveStep1Controller),
    Route("POST", "/media/logo-upload-url", LogoUploadUrlController),
    Route("GET", "/onboarding/step/2", GetStep2Controller),
    Route("PUT", "/onboarding/step/2", SaveStep2Controller),
    Route("GET", "/onboarding/step/3/personas", ListPersonasController),
    Route("POST", "/onboarding/step/3/personas", CreatePersonaController),
    Route("PUT", "/onboarding/step/3/personas/{persona_id}", UpdatePersonaController),
    Route("DELETE", "/onboarding/step/3/personas/{persona_id}", DeletePersonaController),
    Route("PUT", "/onboarding/step/3", AdvanceStep3Controller),
    Route("GET", "/onboarding/step/4/channels", GetChannelsController),
    Route("DELETE", "/onboarding/step/4/channels/{platform}", DisconnectChannelController),
    Route("PUT", "/onboarding/step/4", AdvanceStep4Controller),
    Route("GET", "/social/{platform}/connect", OnboardingSocialConnectController),
    Route("GET", "/social/{platform}/callback", SocialConnectCallbackController),
    Route("POST", "/onboarding/step/5/generate", GenerateDemoController),
    Route("GET", "/onboarding/step/5/status", Step5StatusController),
    Route("GET", "/onboarding/step/5/content", DemoContentController),
    Route("PUT", "/onboarding/step/5/content/{content_id}/approve", ApproveDemoContentController),
    Route("POST", "/onboarding/step/5/content/{content_id}/regenerate", RegenerateDemoContentController),
    Route("PUT", "/onboarding/step/5/complete", CompleteOnboardingController),
]

handler = lambda_router_adapter(ROUTES)
