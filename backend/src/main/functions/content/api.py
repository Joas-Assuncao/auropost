"""api.py — Lambda única do domínio content.

Routes:
  POST   /content/generate
  GET    /content/image-models
  GET    /content/{content_id}
  GET    /workspaces/{workspace_id}/contents
  PATCH  /content/{content_id}/ready
  POST   /content-images/{content_image_id}/variants
  PATCH  /content/{content_id}
  DELETE /content/{content_id}
  PATCH  /content/{content_id}/images
  POST   /content/{content_id}/images/regenerate
  POST   /content/{content_id}/images/retry
  GET    /content/{content_id}/export
"""

from __future__ import annotations

import src.application.controllers.content.content_controllers  # noqa: F401
import src.application.usecases.content.generate_content_usecase  # noqa: F401
import src.application.usecases.content.mutate_content_usecases  # noqa: F401
import src.application.usecases.content.read_content_usecases  # noqa: F401
import src.infra.database.repositories.content_repository  # noqa: F401
import src.infra.database.uow.unit_of_work  # noqa: F401
import src.shared.config.app_config  # noqa: F401
from src.application.controllers.content.content_controllers import (
    CreateImageVariantController,
    DeleteContentController,
    ExportContentController,
    GenerateContentController,
    GetContentController,
    ListContentsController,
    ListImageModelsController,
    MarkContentReadyController,
    RegenerateImagesController,
    RetryImagesController,
    UpdateContentController,
    UpdateImagesController,
)
from src.infra.database.session import init_session_factory
from src.main.adapters.lambda_router_adapter import Route, lambda_router_adapter
from src.shared.config.env import DATABASE_URL

init_session_factory(DATABASE_URL)

# Rotas literais antes das parametrizadas (`/content/image-models` vs `/content/{content_id}`).
ROUTES = [
    Route("POST", "/content/generate", GenerateContentController),
    Route("GET", "/content/image-models", ListImageModelsController),
    Route("GET", "/content/{content_id}", GetContentController),
    Route("GET", "/workspaces/{workspace_id}/contents", ListContentsController),
    Route("PATCH", "/content/{content_id}/ready", MarkContentReadyController),
    Route("POST", "/content-images/{content_image_id}/variants", CreateImageVariantController),
    Route("PATCH", "/content/{content_id}", UpdateContentController),
    Route("DELETE", "/content/{content_id}", DeleteContentController),
    Route("PATCH", "/content/{content_id}/images", UpdateImagesController),
    Route("POST", "/content/{content_id}/images/regenerate", RegenerateImagesController),
    Route("POST", "/content/{content_id}/images/retry", RetryImagesController),
    Route("GET", "/content/{content_id}/export", ExportContentController),
]

handler = lambda_router_adapter(ROUTES)
