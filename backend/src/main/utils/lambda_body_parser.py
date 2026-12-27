"""
lambda_body_parser — faz parse do body do evento Lambda.

Espelho do lambdaBodyParser.ts: trata body nulo, string vazia
e JSON inválido de forma segura.
"""

from __future__ import annotations

import json
from typing import Any

from src.application.errors.http.bad_request import BadRequest


def lambda_body_parser(raw_body: str | None) -> dict[str, Any]:
    if not raw_body:
        return {}
    try:
        parsed = json.loads(raw_body)
        if not isinstance(parsed, dict):
            raise BadRequest("Body deve ser um objeto JSON")
        return parsed
    except json.JSONDecodeError:
        raise BadRequest("Body inválido: não é um JSON válido")
