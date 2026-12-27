from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from unittest.mock import MagicMock, patch

from src.application.workers.external_posts_sync_orchestrator import (
    ExternalPostsSyncOrchestratorHandler,
)
from src.infra.gateways.jobs.base import WorkerKey

_MODULE = "src.application.workers.external_posts_sync_orchestrator"


def _make_account(synced_at=None):
    account = MagicMock()
    account.id = uuid.uuid4()
    account.external_posts_synced_at = synced_at
    return account


class TestExternalPostsSyncOrchestratorHandler:
    def test_skips_when_insights_scope_disabled(self):
        with patch(f"{_MODULE}.instagram_insights_scope_enabled", return_value=False), \
                patch(f"{_MODULE}.session_scope") as session_scope:
            ExternalPostsSyncOrchestratorHandler().handle({})

        session_scope.assert_not_called()

    def test_dispatches_worker_for_never_synced_and_stale_accounts(self):
        never_synced = _make_account(synced_at=None)
        stale = _make_account(synced_at=datetime.now(UTC) - timedelta(days=31))
        session = MagicMock()
        session.query.return_value.filter.return_value.filter.return_value.all.return_value = [
            never_synced,
            stale,
        ]
        dispatcher = MagicMock()

        with patch(f"{_MODULE}.instagram_insights_scope_enabled", return_value=True), \
                patch(f"{_MODULE}.session_scope") as session_scope, \
                patch(f"{_MODULE}.get_worker_dispatcher", return_value=dispatcher):
            session_scope.return_value.__enter__.return_value = session
            session_scope.return_value.__exit__.return_value = False
            ExternalPostsSyncOrchestratorHandler().handle({})

        assert dispatcher.dispatch.call_count == 2
        dispatcher.dispatch.assert_any_call(
            WorkerKey.external_posts_sync,
            {"social_account_id": str(never_synced.id), "force_refresh_metrics": True},
        )

    def test_does_not_dispatch_for_recently_synced_accounts(self):
        session = MagicMock()
        session.query.return_value.filter.return_value.filter.return_value.all.return_value = []
        dispatcher = MagicMock()

        with patch(f"{_MODULE}.instagram_insights_scope_enabled", return_value=True), \
                patch(f"{_MODULE}.session_scope") as session_scope, \
                patch(f"{_MODULE}.get_worker_dispatcher", return_value=dispatcher):
            session_scope.return_value.__enter__.return_value = session
            session_scope.return_value.__exit__.return_value = False
            ExternalPostsSyncOrchestratorHandler().handle({})

        dispatcher.dispatch.assert_not_called()
