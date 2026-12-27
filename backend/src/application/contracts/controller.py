"""
Controller — contrato base para todos os controllers HTTP.

Espelho do Controller.ts:
- `requires_auth = False`  → equivalente a Controller<"public", ...>
- `requires_auth = True`   → equivalente a Controller<"private", ...>

Subclasses declaram schemas Pydantic como atributos de classe:
    body_schema   = SignInBody
    params_schema = GetUserParams
    query_schema  = GetUserQuery

O método `execute()` valida, injeta nos tipos corretos e chama `handle()`.
`handle()` é o único método que subclasses precisam implementar.

Uso:
    @injectable
    class SignInController(Controller):
        requires_auth = False
        body_schema = SignInBody

        def __init__(self, sign_in_usecase: SignInUseCase) -> None:
            self.sign_in_usecase = sign_in_usecase

        async def handle(self, body, params, query, account_id) -> Response:
            result = await self.sign_in_usecase.execute(body)
            return Response(status_code=200, body=result.model_dump())
"""

from __future__ import annotations

import asyncio
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any

from pydantic import BaseModel

from src.application.errors.http.unauthorized import Unauthorized

# ------------------------------------------------------------------ #
#  Tipos de request/response                                           #
# ------------------------------------------------------------------ #

@dataclass
class Request:
    body: dict[str, Any] = field(default_factory=dict)
    params: dict[str, Any] = field(default_factory=dict)
    query: dict[str, Any] = field(default_factory=dict)
    account_id: str | None = None
    cookies: dict[str, str] = field(default_factory=dict)
    email: str | None = None
    raw_body: str | None = None
    """Body original (já decodificado de base64) — p/ assinaturas de webhook."""
    headers: dict[str, str] = field(default_factory=dict)
    """Headers da requisição com chaves em lower-case."""


@dataclass
class Response:
    status_code: int
    body: Any = None
    cookies: list[str] | None = None
    """Set-Cookie strings para API Gateway v2 (httpOnly cookies)."""
    headers: dict[str, str] | None = None
    """Mesclado sobre o default `Content-Type: application/json`."""
    raw_body: str | None = None
    """Quando definido, é enviado como está (sem json.dumps) — arquivos, texto."""
    is_base64: bool = False

    @classmethod
    def redirect(
        cls,
        location: str,
        status_code: int = 302,
        cookies: list[str] | None = None,
    ) -> Response:
        return cls(status_code=status_code, headers={"Location": location}, cookies=cookies)


# ------------------------------------------------------------------ #
#  Controller base                                                     #
# ------------------------------------------------------------------ #

class Controller(ABC):
    """
    Classe base para todos os controllers.

    Atributos de classe a sobrescrever:
        requires_auth  (bool)           — exige account_id preenchido
        body_schema    (BaseModel|None) — valida request.body
        params_schema  (BaseModel|None) — valida request.params (path params)
        query_schema   (BaseModel|None) — valida request.query (query string)
    """

    requires_auth: bool = False
    body_schema: type[BaseModel] | None = None
    params_schema: type[BaseModel] | None = None
    query_schema: type[BaseModel] | None = None

    def execute(self, request: Request) -> Response:
        """
        Pipeline de execução síncrono (chamado pelo lambda_http_adapter).
        Internamente usa asyncio para suportar handle() assíncrono.
        """
        self.request = request
        return asyncio.run(self._execute_async(request))

    async def _execute_async(self, request: Request) -> Response:
        if self.requires_auth and not request.account_id:
            raise Unauthorized("Authentication required")

        parsed_body = (
            self.body_schema.model_validate(request.body)
            if self.body_schema
            else None
        )
        parsed_params = (
            self.params_schema.model_validate(request.params)
            if self.params_schema
            else None
        )
        parsed_query = (
            self.query_schema.model_validate(request.query)
            if self.query_schema
            else None
        )

        return await self.handle(
            parsed_body,
            parsed_params,
            parsed_query,
            request.account_id,
            request.cookies,
        )

    @abstractmethod
    async def handle(
        self,
        body: Any,
        params: Any,
        query: Any,
        account_id: str | None,
        cookies: dict[str, str] | None = None,
    ) -> Response:
        """Implementado por cada controller concreto."""
        ...


class SyncController(ABC):
    """
    Variante síncrona do Controller para lambdas que não fazem I/O assíncrono.

    Evita o overhead de `asyncio.run()` por request quando o handle() não
    precisa de await (ex.: chamadas boto3 puras, UoW síncrono).
    """

    requires_auth: bool = False
    body_schema: type[BaseModel] | None = None
    params_schema: type[BaseModel] | None = None
    query_schema: type[BaseModel] | None = None

    def execute(self, request: Request) -> Response:
        self.request = request
        if self.requires_auth and not request.account_id:
            raise Unauthorized("Authentication required")

        parsed_body = (
            self.body_schema.model_validate(request.body)
            if self.body_schema
            else None
        )
        parsed_params = (
            self.params_schema.model_validate(request.params)
            if self.params_schema
            else None
        )
        parsed_query = (
            self.query_schema.model_validate(request.query)
            if self.query_schema
            else None
        )

        return self.handle(
            parsed_body,
            parsed_params,
            parsed_query,
            request.account_id,
            request.cookies,
        )

    @abstractmethod
    def handle(
        self,
        body: Any,
        params: Any,
        query: Any,
        account_id: str | None,
        cookies: dict[str, str] | None = None,
    ) -> Response:
        ...
