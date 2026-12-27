"""
WorkerHandler — contrato base para lambdas não-HTTP (invoke assíncrono / cron).

Espelho de `Controller`/`SyncController` (src/application/contracts/controller.py)
para o mundo dos workers: sem request/response HTTP, apenas um payload de
entrada (o `event` do Lambda, já sem envelope de API Gateway) e nenhum retorno
— o resultado observável é efeito colateral (grava no banco, dispara outro
lambda, envia e-mail etc.), igual ao padrão dos workers legacy
(`backend/functions/*_worker/handler.py`).

Uso:
    @injectable
    class EditorialPlanExpiryWorkerHandler(WorkerHandler):
        def __init__(self, uow: UnitOfWork) -> None:
            self.uow = uow

        def handle(self, payload: dict[str, Any]) -> None:
            ...
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class WorkerHandler(ABC):
    @abstractmethod
    def handle(self, payload: dict[str, Any]) -> None:
        """Implementado por cada worker concreto."""
        ...
