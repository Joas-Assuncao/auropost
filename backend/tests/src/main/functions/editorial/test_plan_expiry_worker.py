"""Integração do entrypoint src/main/functions/editorial/plan_expiry_worker.py."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from sqlalchemy.orm import Session

from src.kernel.di.registry import Registry

Registry.get_instance().register_factory(Session, MagicMock)

with patch("src.infra.database.session.init_session_factory"):
    from src.main.functions.editorial.plan_expiry_worker import handler


class TestPlanExpiryWorkerEntrypoint:
    def test_dispatches_to_worker_handler(self):
        with patch(
            "src.application.workers.editorial_plan_expiry_worker.EditorialPlanExpiryWorkerHandler.handle"
        ) as handle:
            handler({}, None)

        handle.assert_called_once_with({})
