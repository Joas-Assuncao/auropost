"""Integração do entrypoint src/main/functions/insights/collect_worker.py."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from sqlalchemy.orm import Session

from src.kernel.di.registry import Registry

Registry.get_instance().register_factory(Session, MagicMock)

with patch("src.infra.database.session.init_session_factory"):
    from src.main.functions.insights.collect_worker import handler


class TestCollectWorkerEntrypoint:
    def test_dispatches_to_worker_handler(self):
        payload = {"social_account_id": "acc1", "publications": []}
        with patch(
            "src.application.workers.insights_collect_worker.InsightsCollectWorkerHandler.handle"
        ) as handle:
            handler(payload, None)

        handle.assert_called_once_with(payload)
