"""
FunctionHandler — contrato para lambdas invocadas de forma síncrona
(`InvocationType=RequestResponse`) que devolvem um payload ao chamador.

Difere de `WorkerHandler` (fire-and-forget, sem retorno): aqui o dict retornado
por `handle()` é o payload de resposta do Lambda. Caso de uso: `image_adapter`,
chamado pelo worker de publicação do Instagram para adaptar a imagem antes do
upload.

Uso:
    @injectable
    class ImageAdapterFunction(FunctionHandler):
        def handle(self, payload: dict[str, Any]) -> dict[str, Any]:
            ...
            return {"image_url": url, "method": "smartcrop"}
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class FunctionHandler(ABC):
    @abstractmethod
    def handle(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Implementado por cada função concreta."""
        ...
