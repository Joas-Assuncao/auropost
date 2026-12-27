"""
lambda_http_adapter — traduz evento API Gateway ↔ Controller.

Pipeline de execução completo:
  1. Abre request_scope() — habilita cache scoped no Registry
  2. Resolve o Controller (instância nova por request — evita Session "envenenada")
  3. Parse body + path params + query string
  4. Extrai account_id do authorizer JWT (rotas privadas) via Bearer ou cookie
  5. Extrai cookies da requisição
  6. Executa o controller
  7. Serializa resposta com cookies httpOnly (multiValueHeaders) se presentes
  8. No `finally`: fecha qualquer Session pendente do scope (limpeza defensiva)

Tratamento de erros (em ordem):
  Pydantic ValidationError → 400 VALIDATION
  Cognito ClientError      → código mapeado
  HttpError                → status_code/code/message
  ApplicationError         → status_code/code/message
  Qualquer outro           → 500 INTERNAL_SERVER_ERROR

Uso:
    handler = lambda_http_adapter(LoginController)
    # handler(event, context) é chamado pelo Lambda Runtime
"""

from __future__ import annotations

import base64
import json
import logging
from collections.abc import Callable
from typing import Any

from pydantic import ValidationError

from src.application.contracts.controller import (
    Controller,
    Request,
    Response,
    SyncController,
)
from src.application.errors.application.application_error import ApplicationError
from src.application.errors.cognito.map_cognito_error import map_cognito_error
from src.application.errors.error_code import ErrorCode
from src.application.errors.http.http_error import HttpError
from src.kernel.di.registry import Registry
from src.main.utils.jwt_validator import validate_id_token
from src.main.utils.lambda_body_parser import lambda_body_parser
from src.main.utils.lambda_error_response import lambda_error_response
from src.shared.config.env import (
    COGNITO_CLIENT_ID,
    COGNITO_ISSUER,
    JWKS_URL,
)

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

LambdaHandler = Callable[[dict[str, Any], Any], dict[str, Any]]
ControllerType = type[Controller] | type[SyncController]


def _parse_request_cookies(event: dict[str, Any]) -> dict[str, str]:
    raw_cookies: list[str] = event.get("cookies") or []
    result: dict[str, str] = {}
    for cookie in raw_cookies:
        if "=" in cookie:
            name, _, value = cookie.partition("=")
            result[name.strip()] = value.strip()
    return result


def _extract_bearer_token(event: dict[str, Any]) -> str | None:
    headers = event.get("headers") or {}
    auth_header = headers.get("authorization") or headers.get("Authorization") or ""
    if auth_header.startswith("Bearer "):
        return auth_header[7:]
    return None


def _resolve_jwt_claims(event: dict[str, Any], cookies: dict[str, str]) -> dict[str, Any]:
    request_context = event.get("requestContext") or {}
    authorizer = request_context.get("authorizer") or {}
    jwt_claims = (authorizer.get("jwt") or {}).get("claims") or {}
    if jwt_claims:
        return jwt_claims

    token = _extract_bearer_token(event) or cookies.get("id_token")
    return validate_id_token(
        token or "",
        audience=COGNITO_CLIENT_ID,
        issuer=COGNITO_ISSUER,
        jwks_url=JWKS_URL,
    )


def _normalize_headers(event: dict[str, Any]) -> dict[str, str]:
    return {str(k).lower(): str(v) for k, v in (event.get("headers") or {}).items()}


def _extract_raw_body(event: dict[str, Any]) -> str | None:
    raw = event.get("body")
    if raw is None:
        return None
    if event.get("isBase64Encoded"):
        return base64.b64decode(raw).decode("utf-8", errors="replace")
    return raw


def _parse_json_body(raw_body: str | None, headers: dict[str, str]) -> dict[str, Any]:
    # Bodies não-JSON (form, texto, binário) não devem virar 400: o controller lê `raw_body`.
    content_type = headers.get("content-type", "")
    looks_json = "json" in content_type or (raw_body or "").lstrip()[:1] in ("{", "")
    return lambda_body_parser(raw_body) if looks_json else {}


def _serialize_response(response: Response) -> dict[str, Any]:
    headers = {"Content-Type": "application/json", **(response.headers or {})}
    if response.raw_body is not None:
        body = response.raw_body
    else:
        body = json.dumps(response.body) if response.body is not None else ""
    result: dict[str, Any] = {
        "statusCode": response.status_code,
        "headers": headers,
        "body": body,
    }
    if response.is_base64:
        result["isBase64Encoded"] = True
    if response.cookies:
        result["cookies"] = response.cookies
    return result


def _resolve_account_id(claims: dict[str, Any]) -> str | None:
    return (
        claims.get("custom:db_user_id")
        or claims.get("internalId")
        or claims.get("sub")
    )


def cleanup_session(scoped_instances: dict[type, Any]) -> None:
    """Fecha Session no cache do scope — protege contra session 'envenenada' entre requests.

    Usa duck-typing para não importar sqlalchemy em lambdas sem-DB (ex.: authLogin).
    """
    for instance in scoped_instances.values():
        if not (hasattr(instance, "close") and hasattr(instance, "in_transaction")):
            continue
        try:
            if instance.in_transaction():
                instance.rollback()
        except Exception:
            logger.warning("Falha ao fazer rollback da Session no cleanup", exc_info=True)
        try:
            instance.close()
        except Exception:
            logger.warning("Falha ao fechar Session no cleanup", exc_info=True)


def handle_http_event(
    event: dict[str, Any],
    controller_type: ControllerType,
    path_params_override: dict[str, str] | None = None,
) -> dict[str, Any]:
    """
    Núcleo do pipeline HTTP (parse → auth → execute → serializa/erro), reusável
    tanto pelo `lambda_http_adapter` (1 controller por Lambda) quanto pelo
    `lambda_router_adapter` (múltiplas rotas por Lambda — ver §15.6 exceção de
    limite de recursos CloudFormation).

    `path_params_override`, quando informado, substitui `event["pathParameters"]`
    — usado pelo router adapter, que extrai os params da própria URL casada.
    Deve ser chamado de dentro de um `registry.request_scope()` já aberto pelo
    chamador (que também é responsável por `cleanup_session` no `finally`).
    """
    registry = Registry.get_instance()
    try:
        controller = registry.resolve(controller_type)

        headers = _normalize_headers(event)
        raw_body = _extract_raw_body(event)
        body = _parse_json_body(raw_body, headers)
        params = path_params_override if path_params_override is not None else (event.get("pathParameters") or {})
        query = event.get("queryStringParameters") or {}
        request_cookies = _parse_request_cookies(event)

        account_id: str | None = None
        email: str | None = None
        if controller.requires_auth:
            claims = _resolve_jwt_claims(event, request_cookies)
            account_id = _resolve_account_id(claims)
            email = claims.get("email")

        request = Request(
            body=body,
            params=params,
            query=query,
            account_id=account_id,
            cookies=request_cookies,
            email=email,
            raw_body=raw_body,
            headers=headers,
        )
        response = controller.execute(request)
        return _serialize_response(response)

    except ValidationError as exc:
        errors = [
            {"field": ".".join(str(loc) for loc in err["loc"]), "error": err["msg"]}
            for err in exc.errors()
        ]
        return lambda_error_response(400, ErrorCode.VALIDATION, errors)

    except Exception as exc:
        logger.error("Exception caught in adapter: type=%s msg=%s", type(exc).__name__, exc, exc_info=True)

        cognito_response = map_cognito_error(exc)
        if cognito_response:
            logger.error("Mapped as Cognito error: %s", cognito_response)
            return lambda_error_response(
                cognito_response["statusCode"],
                cognito_response["body"]["code"],
                cognito_response["body"]["message"],
            )

        if isinstance(exc, HttpError):
            logger.error("HttpError %s %s: %s", exc.status_code, exc.code, exc.message)
            return lambda_error_response(exc.status_code, exc.code, exc.message)

        if isinstance(exc, ApplicationError):
            logger.error("ApplicationError %s %s: %s", exc.status_code, exc.code, exc.message)
            return lambda_error_response(exc.status_code, exc.code, exc.message, **getattr(exc, "extra", {}))

        logger.exception("Unhandled exception in Lambda handler: %s", exc)
        return lambda_error_response(
            500,
            ErrorCode.INTERNAL_SERVER_ERROR,
            "Internal server error",
        )


def lambda_http_adapter(controller_type: ControllerType) -> LambdaHandler:
    """
    Retorna handler(event, context). O Controller é resolvido por request
    (não no boot) para evitar reuso de Session entre invocações warm.
    """

    def handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
        registry = Registry.get_instance()
        with registry.request_scope() as scope:
            try:
                return handle_http_event(event, controller_type)
            finally:
                cleanup_session(scope.instances)

    return handler
