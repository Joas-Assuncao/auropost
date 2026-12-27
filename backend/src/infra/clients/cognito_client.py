"""
cognito_client.py — cliente boto3 do Cognito (singleton por Lambda).

Espelho do cognitoClient.ts: criado uma vez e reusado entre invocações.
"""

from __future__ import annotations

from typing import Any

import boto3

_client: Any | None = None


def get_cognito_client(region: str = "sa-east-1") -> Any:
    """Retorna singleton do cliente boto3 para cognito-idp."""
    global _client
    if _client is None:
        _client = boto3.client("cognito-idp", region_name=region)
    return _client
