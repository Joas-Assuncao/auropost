"""Tests for SSM secret resolution with env var fallback and caching."""
from __future__ import annotations

from unittest.mock import MagicMock, patch

from src.infra.gateways.secrets.ssm import SecretGroup, clear_cache, get_secret


def test_returns_env_var_without_ssm_call(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "from-env")
    with patch("src.infra.gateways.secrets.ssm.boto3") as mock_boto3:
        result = get_secret(SecretGroup.LLM, "openai-api-key")
    assert result == "from-env"
    mock_boto3.client.assert_not_called()


def test_fetches_from_ssm_when_env_not_set(monkeypatch):
    monkeypatch.delenv("GROK_API_KEY", raising=False)
    monkeypatch.setenv("STAGE", "dev")
    mock_ssm = MagicMock()
    mock_paginator = MagicMock()
    mock_paginator.paginate.return_value = [
        {"Parameters": [{"Name": "/auropost/dev/llm/grok-api-key", "Value": "grok-secret"}]}
    ]
    mock_ssm.get_paginator.return_value = mock_paginator
    with patch("src.infra.gateways.secrets.ssm.boto3") as mock_boto3:
        mock_boto3.client.return_value = mock_ssm
        result = get_secret(SecretGroup.LLM, "grok-api-key")
    assert result == "grok-secret"


def test_caches_group_after_first_ssm_call(monkeypatch):
    monkeypatch.delenv("GROK_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setenv("STAGE", "dev")
    mock_ssm = MagicMock()
    mock_paginator = MagicMock()
    mock_paginator.paginate.return_value = [
        {
            "Parameters": [
                {"Name": "/auropost/dev/llm/grok-api-key", "Value": "grok-val"},
                {"Name": "/auropost/dev/llm/gemini-api-key", "Value": "gemini-val"},
            ]
        }
    ]
    mock_ssm.get_paginator.return_value = mock_paginator
    with patch("src.infra.gateways.secrets.ssm.boto3") as mock_boto3:
        mock_boto3.client.return_value = mock_ssm
        get_secret(SecretGroup.LLM, "grok-api-key")
        get_secret(SecretGroup.LLM, "gemini-api-key")
    assert mock_ssm.get_paginator.call_count == 1


def test_returns_empty_string_for_missing_secret(monkeypatch):
    monkeypatch.delenv("MISSING_KEY", raising=False)
    monkeypatch.setenv("STAGE", "dev")
    mock_ssm = MagicMock()
    mock_paginator = MagicMock()
    mock_paginator.paginate.return_value = [{"Parameters": []}]
    mock_ssm.get_paginator.return_value = mock_paginator
    with patch("src.infra.gateways.secrets.ssm.boto3") as mock_boto3:
        mock_boto3.client.return_value = mock_ssm
        result = get_secret(SecretGroup.OAUTH, "missing-key")
    assert result == ""


def test_clear_cache_forces_refetch(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setenv("STAGE", "dev")
    mock_ssm = MagicMock()
    mock_paginator = MagicMock()
    mock_paginator.paginate.return_value = [
        {"Parameters": [{"Name": "/auropost/dev/llm/openai-api-key", "Value": "v1"}]}
    ]
    mock_ssm.get_paginator.return_value = mock_paginator
    with patch("src.infra.gateways.secrets.ssm.boto3") as mock_boto3:
        mock_boto3.client.return_value = mock_ssm
        get_secret(SecretGroup.LLM, "openai-api-key")
        clear_cache()
        get_secret(SecretGroup.LLM, "openai-api-key")
    assert mock_ssm.get_paginator.call_count == 2
