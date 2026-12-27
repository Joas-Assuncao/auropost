"""Integração do entrypoint src/main/functions/onboarding/logo_describe_worker.py."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from sqlalchemy.orm import Session

from src.kernel.di.registry import Registry

Registry.get_instance().register_factory(Session, MagicMock)

with patch("src.infra.database.session.init_session_factory"):
    from src.main.functions.onboarding.logo_describe_worker import handler


class TestLogoDescribeWorkerEntrypoint:
    def test_dispatches_to_worker_handler(self):
        payload = {"workspace_id": "ws1", "logo_url": "https://cdn/logo.png"}
        with patch("src.application.workers.logo_describe_worker.LogoDescribeWorkerHandler.handle") as handle:
            handler(payload, None)

        handle.assert_called_once_with(payload)
