"""image_adapter.py — entry point Lambda para a função síncrona de adaptação de imagem (RequestResponse)."""

from __future__ import annotations

import src.application.functions.image_adapter_function  # noqa: F401
import src.shared.config.app_config  # noqa: F401
from src.application.functions.image_adapter_function import ImageAdapterFunction
from src.main.adapters.lambda_function_adapter import lambda_function_adapter

handler = lambda_function_adapter(ImageAdapterFunction)
