"""
lambda_worker_adapter — traduz evento (invoke assíncrono ou EventBridge
scheduled) ↔ WorkerHandler. Equivalente ao `lambda_http_adapter`, mas para os
13 workers legacy que não respondem a API Gateway (geração de conteúdo,
publicação social, lembretes, jobs agendados — ver Fase 6 de `refactor-052`).

Pipeline:
  1. Abre request_scope() — mesmo cache scoped do Registry usado no HTTP.
  2. Resolve o WorkerHandler (instância nova por invocação).
  3. Chama `handler.handle(event)` — o worker recebe o payload bruto e decide
     como parseá-lo (Pydantic, dict simples, etc.).
  4. Loga e RE-LANÇA qualquer exceção não tratada — preserva a semântica de
     retry/DLQ do Lambda (`onError` no sls yml), ao contrário do HTTP adapter,
     que sempre responde 200/4xx/5xx. Um worker que precisa "engolir" um erro
     específico (como o legacy `editorial_plan_expiry_worker`) faz isso dentro
     do próprio `handle()`, não aqui.
  5. No `finally`: fecha qualquer Session pendente do scope (mesma limpeza
     defensiva do HTTP adapter).

Uso:
    handler = lambda_worker_adapter(EditorialPlanExpiryWorkerHandler)
    # handler(event, context) é chamado pelo Lambda Runtime
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import Any

from src.application.contracts.worker_handler import WorkerHandler
from src.kernel.di.registry import Registry
from src.main.adapters.lambda_http_adapter import cleanup_session

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

LambdaHandler = Callable[[dict[str, Any], Any], None]
WorkerHandlerType = type[WorkerHandler]


def lambda_worker_adapter(handler_type: WorkerHandlerType) -> LambdaHandler:
    """
    Retorna handler(event, context). O WorkerHandler é resolvido por invocação
    (não no boot) para evitar reuso de Session entre invocações warm.
    """

    def handler(event: dict[str, Any], context: Any) -> None:
        registry = Registry.get_instance()
        with registry.request_scope() as scope:
            try:
                worker = registry.resolve(handler_type)
                worker.handle(event)
            except Exception:
                logger.exception(
                    "Unhandled exception in worker %s: event=%s",
                    handler_type.__name__,
                    event,
                )
                raise
            finally:
                cleanup_session(scope.instances)

    return handler
