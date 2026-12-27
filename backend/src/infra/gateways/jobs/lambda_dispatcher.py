from __future__ import annotations

import json
import logging
import os
from typing import Any

import boto3
from botocore.exceptions import ClientError

from src.application.errors.application.application_error import ApplicationError
from src.application.errors.error_code import ErrorCode
from src.infra.gateways.jobs.base import (
    FunctionInvokerPort,
    FunctionKey,
    WorkerDispatcherPort,
    WorkerKey,
)
from src.kernel.di.injectable import injectable

logger = logging.getLogger(__name__)

_ARN_ENV_BY_WORKER_KEY: dict[str, str] = {
    WorkerKey.analysis: "ANALYSIS_WORKER_ARN",
    WorkerKey.anchor_image: "ANCHOR_IMAGE_WORKER_ARN",
    WorkerKey.approval_reminder: "APPROVAL_REMINDER_WORKER_ARN",
    WorkerKey.content_generate: "CONTENT_GENERATE_WORKER_ARN",
    WorkerKey.content_generate_images: "CONTENT_GENERATE_IMAGES_WORKER_ARN",
    WorkerKey.content_publish_instagram: "CONTENT_PUBLISH_INSTAGRAM_WORKER_ARN",
    WorkerKey.content_publish_linkedin: "CONTENT_PUBLISH_LINKEDIN_WORKER_ARN",
    WorkerKey.editorial_plan: "EDITORIAL_PLAN_WORKER_ARN",
    WorkerKey.external_posts_sync: "EXTERNAL_POSTS_SYNC_WORKER_ARN",
    WorkerKey.insights_collect: "INSIGHTS_COLLECT_WORKER_ARN",
    WorkerKey.logo_describe: "LOGO_DESCRIBE_WORKER_ARN",
}

_ARN_ENV_BY_FUNCTION_KEY: dict[str, str] = {
    FunctionKey.image_adapter: "IMAGE_ADAPTER_LAMBDA_ARN",
}

_lambda_client = None


def _get_lambda_client():
    global _lambda_client
    if _lambda_client is None:
        _lambda_client = boto3.client("lambda")
    return _lambda_client


def _resolve_arn(mapping: dict[str, str], key: str) -> str | None:
    env_var = mapping.get(key)
    if not env_var:
        logger.error("Unknown key=%s — no ARN mapping", key)
        return None
    arn = os.environ.get(env_var, "")
    if not arn:
        logger.warning("%s not set — skipping key=%s", env_var, key)
        return None
    return arn


@injectable
class LambdaWorkerDispatcher(WorkerDispatcherPort):
    def dispatch(self, worker_key: str, payload: dict[str, Any]) -> bool:
        worker_arn = _resolve_arn(_ARN_ENV_BY_WORKER_KEY, worker_key)
        if worker_arn is None:
            return False
        try:
            _get_lambda_client().invoke(
                FunctionName=worker_arn,
                InvocationType="Event",
                Payload=json.dumps(payload).encode(),
            )
            logger.info("Dispatched worker_key=%s payload_keys=%s", worker_key, list(payload.keys()))
            return True
        except ClientError:
            logger.exception("Failed to dispatch worker_key=%s", worker_key)
            return False


class FunctionInvocationError(ApplicationError):
    def __init__(self, function_key: str, detail: str) -> None:
        super().__init__(
            f"function {function_key} failed: {detail}",
            ErrorCode.INTERNAL_SERVER_ERROR,
            status_code=502,
        )


@injectable
class LambdaFunctionInvoker(FunctionInvokerPort):
    def invoke_sync(self, function_key: str, payload: dict[str, Any]) -> dict[str, Any]:
        function_arn = _resolve_arn(_ARN_ENV_BY_FUNCTION_KEY, function_key)
        if function_arn is None:
            raise FunctionInvocationError(function_key, "ARN not configured")
        try:
            response = _get_lambda_client().invoke(
                FunctionName=function_arn,
                InvocationType="RequestResponse",
                Payload=json.dumps(payload).encode(),
            )
        except ClientError as exc:
            logger.exception("Failed to invoke function_key=%s", function_key)
            raise FunctionInvocationError(function_key, str(exc)) from exc

        result = json.loads(response["Payload"].read() or b"{}")
        if response.get("FunctionError") or (isinstance(result, dict) and "errorMessage" in result):
            detail = result.get("errorMessage") if isinstance(result, dict) else str(result)
            raise FunctionInvocationError(function_key, str(detail))
        return result if isinstance(result, dict) else {}
