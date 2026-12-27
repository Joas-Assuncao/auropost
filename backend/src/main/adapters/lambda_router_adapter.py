"""
lambda_router_adapter — múltiplas rotas HTTP resolvidas por UMA Lambda.

Exceção sancionada à regra "1 Lambda por endpoint" (§15.6): usada para
consolidar endpoints HTTP por domínio sem criar dezenas de recursos
CloudFormation novos — o stack já bateu no limite de 500 recursos antes.

`fallback` permite domínios híbridos durante a migração legacy → Clean Arch:
rotas Clean Arch casam primeiro; o que sobrar é delegado ao handler legacy
(FastAPI+Mangum) do mesmo domínio. Sem `fallback`, rota desconhecida → 404.

Reusa o mesmo pipeline do `lambda_http_adapter` (parse, auth, execução,
serialização de erro) via `handle_http_event`; a única diferença é a
resolução da rota: casa `(method, rawPath)` do evento HTTP API v2 contra uma
tabela de `Route(method, path_template, controller)` e extrai os path params
nomeados do template (ex.: `/contents/{content_id}` → `{"content_id": "..."}`),
substituindo `pathParameters` do evento original.

Uso:
    ROUTES = [
        Route("GET", "/ideas", ListIdeasController),
        Route("GET", "/ideas/{idea_id}", GetIdeaController),
        Route("POST", "/ideas/{idea_id}/status", UpdateIdeaStatusController),
    ]
    handler = lambda_router_adapter(ROUTES)
    handler = lambda_router_adapter(ROUTES, fallback=Mangum(legacy_app))
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from typing import Any

from src.application.errors.error_code import ErrorCode
from src.kernel.di.registry import Registry
from src.main.adapters.lambda_http_adapter import (
    ControllerType,
    LambdaHandler,
    cleanup_session,
    handle_http_event,
)
from src.main.utils.lambda_error_response import lambda_error_response

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

_PARAM_RE = re.compile(r"\{(\w+)\}")


@dataclass(frozen=True)
class Route:
    method: str
    path: str
    controller: ControllerType

    def __post_init__(self) -> None:
        object.__setattr__(self, "method", self.method.upper())
        pattern = _PARAM_RE.sub(r"(?P<\1>[^/]+)", self.path.rstrip("/") or "/")
        object.__setattr__(self, "_compiled", re.compile(f"^{pattern}$"))

    def match(self, path: str) -> dict[str, str] | None:
        m = self._compiled.match(path.rstrip("/") or "/")  # type: ignore[attr-defined]
        return m.groupdict() if m else None


def _extract_method_and_path(event: dict[str, Any]) -> tuple[str, str]:
    http = (event.get("requestContext") or {}).get("http") or {}
    method = http.get("method") or event.get("httpMethod") or ""
    path = event.get("rawPath") or http.get("path") or event.get("path") or ""
    return method.upper(), path


def lambda_router_adapter(
    routes: list[Route],
    fallback: LambdaHandler | None = None,
) -> LambdaHandler:
    """Retorna handler(event, context) que despacha para a rota casada."""

    def handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
        method, path = _extract_method_and_path(event)

        for route in routes:
            if route.method != method:
                continue
            path_params = route.match(path)
            if path_params is None:
                continue

            registry = Registry.get_instance()
            with registry.request_scope() as scope:
                try:
                    return handle_http_event(event, route.controller, path_params_override=path_params)
                finally:
                    cleanup_session(scope.instances)

        if fallback is not None:
            return fallback(event, context)

        logger.warning("lambda_router_adapter: no route matched method=%s path=%s", method, path)
        return lambda_error_response(404, ErrorCode.NOT_FOUND, "Route not found")

    return handler
