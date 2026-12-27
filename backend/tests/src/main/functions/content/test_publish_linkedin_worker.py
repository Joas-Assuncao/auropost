"""Integração do entrypoint src/main/functions/content/publish_linkedin_worker.py."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from sqlalchemy.orm import Session

from src.kernel.di.registry import Registry

Registry.get_instance().register_factory(Session, MagicMock)

with patch("src.infra.database.session.init_session_factory"):
    from src.main.functions.content.publish_linkedin_worker import handler


class TestPublishLinkedinWorkerEntrypoint:
    def test_dispatches_to_worker_handler(self):
        payload = {"publication_id": "pub1"}
        with patch(
            "src.application.workers.content_publish_linkedin_worker.ContentPublishLinkedinWorkerHandler.handle"
        ) as handle:
            handler(payload, None)

        handle.assert_called_once_with(payload)
