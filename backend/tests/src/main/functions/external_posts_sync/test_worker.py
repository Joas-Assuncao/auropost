"""Integração do entrypoint src/main/functions/external_posts_sync/worker.py."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from sqlalchemy.orm import Session

from src.kernel.di.registry import Registry

Registry.get_instance().register_factory(Session, MagicMock)

with patch("src.infra.database.session.init_session_factory"):
    from src.main.functions.external_posts_sync.worker import handler


class TestExternalPostsSyncWorkerEntrypoint:
    def test_dispatches_to_worker_handler(self):
        with patch(
            "src.application.workers.external_posts_sync_worker.ExternalPostsSyncWorkerHandler.handle"
        ) as handle:
            handler({"social_account_id": "abc", "force_refresh_metrics": False}, None)

        handle.assert_called_once_with({"social_account_id": "abc", "force_refresh_metrics": False})
