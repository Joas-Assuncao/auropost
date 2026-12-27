"""Runtime secret resolution via AWS SSM Parameter Store.

Secrets are fetched lazily (first access per group) and cached in memory
for the lifetime of the Lambda container. Environment variables take
priority — set them to override SSM in local dev or tests.

Naming convention in SSM: /auropost/{stage}/{group}/{name-kebab}
"""
from __future__ import annotations

import logging
import os
from enum import Enum

import boto3

logger = logging.getLogger(__name__)

_cache: dict[str, dict[str, str]] = {}


class SecretGroup(str, Enum):
    CRYPTO = "crypto"
    OAUTH = "oauth"
    LLM = "llm"


def _env_var_name(name: str) -> str:
    return name.upper().replace("-", "_")


def _load_group(group: SecretGroup) -> None:
    stage = os.environ.get("STAGE", "dev")
    path = f"/auropost/{stage}/{group.value}/"
    ssm = boto3.client("ssm", region_name=os.environ.get("AWS_REGION", "sa-east-1"))
    params: dict[str, str] = {}
    paginator = ssm.get_paginator("get_parameters_by_path")
    for page in paginator.paginate(Path=path, WithDecryption=True):
        for p in page["Parameters"]:
            key = p["Name"].removeprefix(path)
            params[key] = p["Value"]
    _cache[group.value] = params
    logger.info("loaded %d secrets from SSM group %s", len(params), group.value)


def get_secret(group: SecretGroup, name: str) -> str:
    """Return the secret value, preferring env var fallback over SSM."""
    env_val = os.environ.get(_env_var_name(name))
    if env_val is not None:
        return env_val

    if group.value not in _cache:
        _load_group(group)

    value = _cache.get(group.value, {}).get(name, "")
    if not value:
        logger.warning("secret %s/%s not found in SSM", group.value, name)
    return value


def clear_cache() -> None:
    """Clear all cached secrets (useful in tests)."""
    _cache.clear()
