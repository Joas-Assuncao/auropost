"""
lambda_function_adapter — traduz invoke síncrono (RequestResponse) ↔ FunctionHandler.

Mesmo pipeline do `lambda_worker_adapter` (request_scope, resolução por
invocação, re-lança exceções, limpeza de Session), com uma diferença: o dict
retornado por `handle()` vira o payload de resposta do Lambda, lido pelo
chamador via `LambdaFunctionInvoker.invoke_sync`.

Uso:
    handler = lambda_function_adapter(ImageAdapterFunction)
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import Any

from src.application.contracts.function_handler import FunctionHandler
from src.kernel.di.registry import Registry
from src.main.adapters.lambda_http_adapter import cleanup_session

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

LambdaHandler = Callable[[dict[str, Any], Any], dict[str, Any]]
FunctionHandlerType = type[FunctionHandler]


def lambda_function_adapter(handler_type: FunctionHandlerType) -> LambdaHandler:
    def handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
        registry = Registry.get_instance()
        with registry.request_scope() as scope:
            try:
                function = registry.resolve(handler_type)
                return function.handle(event)
            except Exception:
                logger.exception(
                    "Unhandled exception in function %s: event=%s",
                    handler_type.__name__,
                    event,
                )
                raise
            finally:
                cleanup_session(scope.instances)

    return handler
