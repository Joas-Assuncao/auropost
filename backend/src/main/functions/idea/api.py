"""api.py — Lambda única do domínio idea.

Routes:
  GET    /ideas
  POST   /ideas
  GET    /ideas/{idea_id}
  PATCH  /ideas/{idea_id}
  PATCH  /ideas/{idea_id}/status
  DELETE /ideas/{idea_id}
  POST   /ideas/{idea_id}/reference-files/presigned-url
"""

from __future__ import annotations

import src.application.controllers.idea.mutation_controllers  # noqa: F401
import src.application.usecases.idea.create_idea_usecase  # noqa: F401
import src.application.usecases.idea.create_reference_upload_url_usecase  # noqa: F401
import src.application.usecases.idea.delete_idea_usecase  # noqa: F401
import src.application.usecases.idea.update_idea_status_usecase  # noqa: F401
import src.application.usecases.idea.update_idea_usecase  # noqa: F401
import src.main.functions.idea.get  # noqa: F401
import src.main.functions.idea.list  # noqa: F401
from src.application.controllers.idea.get_idea_controller import GetIdeaController
from src.application.controllers.idea.list_ideas_controller import ListIdeasController
from src.application.controllers.idea.mutation_controllers import (
    CreateIdeaController,
    CreateReferenceUploadUrlController,
    DeleteIdeaController,
    UpdateIdeaController,
    UpdateIdeaStatusController,
)
from src.main.adapters.lambda_router_adapter import Route, lambda_router_adapter

ROUTES = [
    Route("GET", "/ideas", ListIdeasController),
    Route("POST", "/ideas", CreateIdeaController),
    Route("GET", "/ideas/{idea_id}", GetIdeaController),
    Route("PATCH", "/ideas/{idea_id}", UpdateIdeaController),
    Route("PATCH", "/ideas/{idea_id}/status", UpdateIdeaStatusController),
    Route("DELETE", "/ideas/{idea_id}", DeleteIdeaController),
    Route("POST", "/ideas/{idea_id}/reference-files/presigned-url", CreateReferenceUploadUrlController),
]

handler = lambda_router_adapter(ROUTES)
