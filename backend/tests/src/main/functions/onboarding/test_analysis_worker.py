"""Integração do entrypoint src/main/functions/onboarding/analysis_worker.py."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from sqlalchemy.orm import Session

from src.kernel.di.registry import Registry

Registry.get_instance().register_factory(Session, MagicMock)

with patch("src.infra.database.session.init_session_factory"):
    from src.main.functions.onboarding.analysis_worker import handler


class TestAnalysisWorkerEntrypoint:
    def test_dispatches_to_worker_handler(self):
        payload = {"workspace_id": "ws1", "site_url": "https://example.com"}
        with patch("src.application.workers.analysis_worker.AnalysisWorkerHandler.handle") as handle:
            handler(payload, None)

        handle.assert_called_once_with(payload)
