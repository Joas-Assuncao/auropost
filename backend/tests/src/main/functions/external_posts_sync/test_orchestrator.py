"""Integração do entrypoint src/main/functions/external_posts_sync/orchestrator.py."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from sqlalchemy.orm import Session

from src.kernel.di.registry import Registry

Registry.get_instance().register_factory(Session, MagicMock)

with patch("src.infra.database.session.init_session_factory"):
    from src.main.functions.external_posts_sync.orchestrator import handler


class TestExternalPostsSyncOrchestratorEntrypoint:
    def test_dispatches_to_worker_handler(self):
        with patch(
            "src.application.workers.external_posts_sync_orchestrator.ExternalPostsSyncOrchestratorHandler.handle"
        ) as handle:
            handler({}, None)

        handle.assert_called_once_with({})
