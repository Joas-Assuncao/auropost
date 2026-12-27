"""
lambda_error_response — formata respostas de erro do Lambda.

Espelho do lambdaErrorResponse.ts: todos os erros saem no mesmo formato:
{
  "statusCode": 400,
  "body": "{\"code\": \"VALIDATION\", \"message\": [...]}"
}
"""

from __future__ import annotations

import json
from typing import Any

from src.application.errors.error_code import ErrorCode


def lambda_error_response(
    status_code: int,
    code: ErrorCode | str,
    message: Any,
    **extra: Any,
) -> dict[str, Any]:
    payload = {"code": code.value if isinstance(code, ErrorCode) else str(code), "message": message, **extra}
    return {
        "statusCode": status_code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(payload),
    }
