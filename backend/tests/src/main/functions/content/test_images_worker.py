"""Integração do entrypoint src/main/functions/content/images_worker.py."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from sqlalchemy.orm import Session

from src.kernel.di.registry import Registry

Registry.get_instance().register_factory(Session, MagicMock)

with patch("src.infra.database.session.init_session_factory"):
    from src.main.functions.content.images_worker import handler


class TestImagesWorkerEntrypoint:
    def test_dispatches_to_worker_handler(self):
        payload = {"content_id": "c1", "workspace_id": "ws1", "image_prompt": "x"}
        with patch(
            "src.application.workers.content_generate_images_worker.ContentGenerateImagesWorkerHandler.handle"
        ) as handle:
            handler(payload, None)

        handle.assert_called_once_with(payload)
