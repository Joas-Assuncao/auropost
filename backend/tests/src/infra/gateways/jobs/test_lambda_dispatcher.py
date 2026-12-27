from __future__ import annotations

import io
import json
from unittest.mock import MagicMock, patch

import pytest
from botocore.exceptions import ClientError

from src.infra.gateways.jobs.base import FunctionKey, WorkerKey
from src.infra.gateways.jobs.lambda_dispatcher import (
    _ARN_ENV_BY_WORKER_KEY,
    FunctionInvocationError,
    LambdaFunctionInvoker,
    LambdaWorkerDispatcher,
)

_ARN = "arn:aws:lambda:sa-east-1:000000000000:function:x"


def _lambda_response(payload: dict, function_error: str | None = None) -> dict:
    response = {"Payload": io.BytesIO(json.dumps(payload).encode())}
    if function_error:
        response["FunctionError"] = function_error
    return response


class TestLambdaWorkerDispatcher:
    def test_every_worker_key_has_an_env_mapping(self):
        assert set(_ARN_ENV_BY_WORKER_KEY) == set(WorkerKey)

    def test_invokes_async_with_json_payload(self, monkeypatch):
        monkeypatch.setenv("EDITORIAL_PLAN_WORKER_ARN", _ARN)
        client = MagicMock()

        with patch("src.infra.gateways.jobs.lambda_dispatcher._get_lambda_client", return_value=client):
            LambdaWorkerDispatcher().dispatch(WorkerKey.editorial_plan, {"workspace_id": "ws-1"})

        client.invoke.assert_called_once_with(
            FunctionName=_ARN,
            InvocationType="Event",
            Payload=json.dumps({"workspace_id": "ws-1"}).encode(),
        )

    def test_skips_silently_when_arn_missing(self, monkeypatch):
        monkeypatch.delenv("LOGO_DESCRIBE_WORKER_ARN", raising=False)
        client = MagicMock()

        with patch("src.infra.gateways.jobs.lambda_dispatcher._get_lambda_client", return_value=client):
            LambdaWorkerDispatcher().dispatch(WorkerKey.logo_describe, {})

        client.invoke.assert_not_called()

    def test_unknown_key_does_not_raise(self):
        client = MagicMock()

        with patch("src.infra.gateways.jobs.lambda_dispatcher._get_lambda_client", return_value=client):
            LambdaWorkerDispatcher().dispatch("nope", {})

        client.invoke.assert_not_called()

    def test_client_error_is_swallowed(self, monkeypatch):
        monkeypatch.setenv("ANALYSIS_WORKER_ARN", _ARN)
        client = MagicMock()
        client.invoke.side_effect = ClientError({"Error": {"Code": "x", "Message": "y"}}, "Invoke")

        with patch("src.infra.gateways.jobs.lambda_dispatcher._get_lambda_client", return_value=client):
            LambdaWorkerDispatcher().dispatch(WorkerKey.analysis, {})


class TestLambdaFunctionInvoker:
    def test_returns_decoded_payload(self, monkeypatch):
        monkeypatch.setenv("IMAGE_ADAPTER_LAMBDA_ARN", _ARN)
        client = MagicMock()
        client.invoke.return_value = _lambda_response({"image_url": "s3://x"})

        with patch("src.infra.gateways.jobs.lambda_dispatcher._get_lambda_client", return_value=client):
            result = LambdaFunctionInvoker().invoke_sync(FunctionKey.image_adapter, {"a": 1})

        assert result == {"image_url": "s3://x"}
        assert client.invoke.call_args.kwargs["InvocationType"] == "RequestResponse"

    def test_raises_when_arn_missing(self, monkeypatch):
        monkeypatch.delenv("IMAGE_ADAPTER_LAMBDA_ARN", raising=False)

        with pytest.raises(FunctionInvocationError):
            LambdaFunctionInvoker().invoke_sync(FunctionKey.image_adapter, {})

    def test_raises_on_function_error_payload(self, monkeypatch):
        monkeypatch.setenv("IMAGE_ADAPTER_LAMBDA_ARN", _ARN)
        client = MagicMock()
        client.invoke.return_value = _lambda_response({"errorMessage": "boom"}, function_error="Unhandled")

        with patch("src.infra.gateways.jobs.lambda_dispatcher._get_lambda_client", return_value=client), \
                pytest.raises(FunctionInvocationError, match="boom"):
            LambdaFunctionInvoker().invoke_sync(FunctionKey.image_adapter, {})

    def test_wraps_client_error(self, monkeypatch):
        monkeypatch.setenv("IMAGE_ADAPTER_LAMBDA_ARN", _ARN)
        client = MagicMock()
        client.invoke.side_effect = ClientError({"Error": {"Code": "x", "Message": "y"}}, "Invoke")

        with patch("src.infra.gateways.jobs.lambda_dispatcher._get_lambda_client", return_value=client), \
                pytest.raises(FunctionInvocationError):
            LambdaFunctionInvoker().invoke_sync(FunctionKey.image_adapter, {})
