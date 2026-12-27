"""
map_cognito_error — traduz erros boto3 do Cognito em respostas HTTP.

Espelho do mapCognitoError.ts: chamado pelo lambda_http_adapter
no bloco de tratamento de exceções.

Retorna um dict pronto para ser retornado pelo Lambda ou None
se o erro não for de Cognito.
"""

from __future__ import annotations

from typing import Any

from botocore.exceptions import ClientError

from src.application.errors.error_code import ErrorCode


def map_cognito_error(error: Exception) -> dict[str, Any] | None:
    """
    Mapeia ClientError do boto3/Cognito em resposta HTTP formatada.
    Retorna None se o erro não for reconhecido como Cognito.
    """
    if not isinstance(error, ClientError):
        return None

    error_code = error.response.get("Error", {}).get("Code", "")

    mapping: dict[str, tuple[int, ErrorCode, str]] = {
        "NotAuthorizedException": (
            401,
            ErrorCode.COGNITO_USER_NOT_AUTHORIZED,
            "Invalid email or password",
        ),
        "UserNotFoundException": (
            401,
            ErrorCode.COGNITO_USER_NOT_AUTHORIZED,
            "Invalid email or password",
        ),
        "UsernameExistsException": (
            409,
            ErrorCode.COGNITO_USERNAME_EXISTS,
            "Email already in use",
        ),
        "UserNotConfirmedException": (
            403,
            ErrorCode.COGNITO_USER_NOT_AUTHORIZED,
            "User is not confirmed",
        ),
    }

    if error_code not in mapping:
        return None

    status_code, code, message = mapping[error_code]
    return {
        "statusCode": status_code,
        "body": {"code": code, "message": message},
    }
