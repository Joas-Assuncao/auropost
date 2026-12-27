import uuid
from datetime import UTC, datetime
from unittest.mock import MagicMock, patch

from botocore.exceptions import ClientError

from src.infra.gateways.scheduler.eventbridge_scheduler_adapter import (
    EventBridgeSchedulerAdapter,
)

_PUB_ID = uuid.UUID("11111111-1111-1111-1111-111111111111")
_IG_ARN = "arn:aws:lambda:sa-east-1:123:function:ig-worker"
_LI_ARN = "arn:aws:lambda:sa-east-1:123:function:li-worker"
_ROLE_ARN = "arn:aws:iam::123:role/scheduler-target"


def _make_adapter():
    with patch.dict("os.environ", {
        "SCHEDULER_TARGET_ROLE_ARN": _ROLE_ARN,
        "CONTENT_PUBLISH_INSTAGRAM_WORKER_ARN": _IG_ARN,
        "CONTENT_PUBLISH_LINKEDIN_WORKER_ARN": _LI_ARN,
    }):
        return EventBridgeSchedulerAdapter()


class TestEventBridgeSchedulerAdapter:
    def test_create_schedule_calls_aws_with_correct_args(self):
        adapter = _make_adapter()
        mock_client = MagicMock()
        scheduled_at = datetime(2026, 7, 1, 10, 0, 0, tzinfo=UTC)

        with patch("src.infra.gateways.scheduler.eventbridge_scheduler_adapter._get_client", return_value=mock_client), \
             patch.dict("os.environ", {
                 "SCHEDULER_TARGET_ROLE_ARN": _ROLE_ARN,
                 "CONTENT_PUBLISH_INSTAGRAM_WORKER_ARN": _IG_ARN,
             }):
            adapter.create_schedule(_PUB_ID, "instagram", scheduled_at)

        mock_client.create_schedule.assert_called_once()
        call_kwargs = mock_client.create_schedule.call_args[1]
        assert call_kwargs["Name"] == f"pub-{_PUB_ID}"
        assert call_kwargs["ScheduleExpression"] == "at(2026-07-01T10:00:00)"
        assert call_kwargs["FlexibleTimeWindow"] == {"Mode": "OFF"}
        assert call_kwargs["ActionAfterCompletion"] == "DELETE"
        assert call_kwargs["Target"]["Arn"] == _IG_ARN
        assert call_kwargs["Target"]["RoleArn"] == _ROLE_ARN
        assert str(_PUB_ID) in call_kwargs["Target"]["Input"]

    def test_create_schedule_skips_unknown_platform(self):
        adapter = _make_adapter()
        mock_client = MagicMock()

        with patch("src.infra.gateways.scheduler.eventbridge_scheduler_adapter._get_client", return_value=mock_client):
            adapter.create_schedule(_PUB_ID, "tiktok", datetime(2026, 7, 1, tzinfo=UTC))

        mock_client.create_schedule.assert_not_called()

    def test_delete_schedule_calls_aws(self):
        adapter = _make_adapter()
        mock_client = MagicMock()

        with patch("src.infra.gateways.scheduler.eventbridge_scheduler_adapter._get_client", return_value=mock_client):
            adapter.delete_schedule(_PUB_ID)

        mock_client.delete_schedule.assert_called_once_with(
            Name=f"pub-{_PUB_ID}",
            GroupName="default",
        )

    def test_delete_schedule_ignores_not_found(self):
        adapter = _make_adapter()
        mock_client = MagicMock()
        mock_client.delete_schedule.side_effect = ClientError(
            {"Error": {"Code": "ResourceNotFoundException", "Message": "not found"}},
            "DeleteSchedule",
        )

        with patch("src.infra.gateways.scheduler.eventbridge_scheduler_adapter._get_client", return_value=mock_client):
            adapter.delete_schedule(_PUB_ID)  # should not raise

    def test_create_schedule_logs_on_client_error(self):
        adapter = _make_adapter()
        mock_client = MagicMock()
        mock_client.create_schedule.side_effect = ClientError(
            {"Error": {"Code": "InternalServerException", "Message": "oops"}},
            "CreateSchedule",
        )

        with patch("src.infra.gateways.scheduler.eventbridge_scheduler_adapter._get_client", return_value=mock_client), \
             patch.dict("os.environ", {"CONTENT_PUBLISH_INSTAGRAM_WORKER_ARN": _IG_ARN}):
            adapter.create_schedule(_PUB_ID, "instagram", datetime(2026, 7, 1, tzinfo=UTC))  # should not raise
