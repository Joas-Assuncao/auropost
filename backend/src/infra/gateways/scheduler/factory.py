from __future__ import annotations

from src.infra.gateways.scheduler.base import SchedulerPort

_scheduler: SchedulerPort | None = None


def get_scheduler() -> SchedulerPort:
    global _scheduler
    if _scheduler is None:
        from src.infra.gateways.scheduler.eventbridge_scheduler_adapter import (
            EventBridgeSchedulerAdapter,
        )

        _scheduler = EventBridgeSchedulerAdapter()
    return _scheduler
