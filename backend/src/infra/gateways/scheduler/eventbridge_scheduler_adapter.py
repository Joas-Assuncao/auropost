from __future__ import annotations

import json
import logging
import os
import uuid
from datetime import UTC, datetime

import boto3
from botocore.exceptions import ClientError

from src.infra.gateways.scheduler.base import SchedulerPort

logger = logging.getLogger(__name__)

_WORKER_ARN_BY_PLATFORM = {
    "instagram": "CONTENT_PUBLISH_INSTAGRAM_WORKER_ARN",
    "linkedin": "CONTENT_PUBLISH_LINKEDIN_WORKER_ARN",
}

_scheduler_client = None


def _get_client():
    global _scheduler_client
    if _scheduler_client is None:
        _scheduler_client = boto3.client("scheduler")
    return _scheduler_client


class EventBridgeSchedulerAdapter(SchedulerPort):
    @property
    def _target_role_arn(self) -> str:
        return os.environ.get("SCHEDULER_TARGET_ROLE_ARN", "")

    @property
    def _group_name(self) -> str:
        return os.environ.get("SCHEDULER_GROUP_NAME", "default")

    def _schedule_name(self, publication_id: uuid.UUID) -> str:
        return f"pub-{publication_id}"

    def create_schedule(
        self,
        publication_id: uuid.UUID,
        platform: str,
        scheduled_at: datetime,
    ) -> None:
        target_role_arn = self._target_role_arn
        if not target_role_arn:
            logger.error("SCHEDULER_TARGET_ROLE_ARN is not set, cannot create schedule for publication %s", publication_id)
            return

        worker_arn_env = _WORKER_ARN_BY_PLATFORM.get(platform)
        if not worker_arn_env:
            logger.error("no worker ARN env var for platform '%s'", platform)
            return

        worker_arn = os.environ.get(worker_arn_env, "")
        if not worker_arn:
            logger.error("worker ARN env var '%s' is empty", worker_arn_env)
            return

        # Ensure UTC and format as ISO 8601 without microseconds
        if scheduled_at.tzinfo is None:
            scheduled_at = scheduled_at.replace(tzinfo=UTC)
        at_expr = "at(" + scheduled_at.strftime("%Y-%m-%dT%H:%M:%S") + ")"

        try:
            _get_client().create_schedule(
                Name=self._schedule_name(publication_id),
                GroupName=self._group_name,
                ScheduleExpression=at_expr,
                ScheduleExpressionTimezone="UTC",
                FlexibleTimeWindow={"Mode": "OFF"},
                Target={
                    "Arn": worker_arn,
                    "RoleArn": target_role_arn,
                    "Input": json.dumps({"publication_id": str(publication_id)}),
                },
                ActionAfterCompletion="DELETE",
            )
            logger.info("created schedule '%s' at %s for platform=%s", self._schedule_name(publication_id), at_expr, platform)
        except ClientError:
            logger.exception("failed to create schedule for publication %s", publication_id)

    def delete_schedule(self, publication_id: uuid.UUID) -> None:
        name = self._schedule_name(publication_id)
        try:
            _get_client().delete_schedule(Name=name, GroupName=self._group_name)
            logger.info("deleted schedule '%s'", name)
        except ClientError as exc:
            if exc.response["Error"]["Code"] == "ResourceNotFoundException":
                logger.warning("schedule '%s' not found, skipping delete", name)
            else:
                logger.exception("failed to delete schedule '%s'", name)

    def _reminder_name(self, publication_id: uuid.UUID, kind: str) -> str:
        return f"appr-{publication_id}-{kind}"

    def create_reminder(
        self,
        publication_id: uuid.UUID,
        kind: str,
        fire_at: datetime,
    ) -> None:
        target_role_arn = self._target_role_arn
        if not target_role_arn:
            logger.error("SCHEDULER_TARGET_ROLE_ARN is not set, cannot create reminder for publication %s", publication_id)
            return

        worker_arn = os.environ.get("APPROVAL_REMINDER_WORKER_ARN", "")
        if not worker_arn:
            logger.error("APPROVAL_REMINDER_WORKER_ARN is not set, cannot create reminder for publication %s", publication_id)
            return

        if fire_at.tzinfo is None:
            fire_at = fire_at.replace(tzinfo=UTC)
        at_expr = "at(" + fire_at.strftime("%Y-%m-%dT%H:%M:%S") + ")"
        name = self._reminder_name(publication_id, kind)

        try:
            _get_client().create_schedule(
                Name=name,
                GroupName=self._group_name,
                ScheduleExpression=at_expr,
                ScheduleExpressionTimezone="UTC",
                FlexibleTimeWindow={"Mode": "OFF"},
                Target={
                    "Arn": worker_arn,
                    "RoleArn": target_role_arn,
                    "Input": json.dumps({"publication_id": str(publication_id), "kind": kind}),
                },
                ActionAfterCompletion="DELETE",
            )
            logger.info("created reminder '%s' at %s kind=%s", name, at_expr, kind)
        except ClientError as exc:
            if exc.response["Error"]["Code"] == "ConflictException":
                logger.warning("reminder '%s' already exists, skipping", name)
            else:
                logger.exception("failed to create reminder for publication %s kind=%s", publication_id, kind)

    def delete_reminders(self, publication_id: uuid.UUID) -> None:
        for kind in ("24h", "48h"):
            name = self._reminder_name(publication_id, kind)
            try:
                _get_client().delete_schedule(Name=name, GroupName=self._group_name)
                logger.info("deleted reminder '%s'", name)
            except ClientError as exc:
                if exc.response["Error"]["Code"] == "ResourceNotFoundException":
                    logger.warning("reminder '%s' not found, skipping delete", name)
                else:
                    logger.exception("failed to delete reminder '%s'", name)
