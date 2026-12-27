"""Integração do entrypoint src/main/functions/approval/reminder_worker.py."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from sqlalchemy.orm import Session

from src.kernel.di.registry import Registry

Registry.get_instance().register_factory(Session, MagicMock)

with patch("src.infra.database.session.init_session_factory"):
    from src.main.functions.approval.reminder_worker import handler


class TestReminderWorkerEntrypoint:
    def test_dispatches_to_worker_handler(self):
        with patch(
            "src.application.workers.approval_reminder_worker.ApprovalReminderWorkerHandler.handle"
        ) as handle:
            handler({"publication_id": "x", "kind": "24h"}, None)

        handle.assert_called_once_with({"publication_id": "x", "kind": "24h"})
