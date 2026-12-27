"""Integração do entrypoint src/main/functions/content/image_adapter.py."""

from __future__ import annotations

from unittest.mock import patch

from src.main.functions.content.image_adapter import handler


class TestImageAdapterEntrypoint:
    def test_dispatches_to_function_handler_and_returns_its_result(self):
        payload = {
            "content_image_id": "img1",
            "content_id": "content1",
            "workspace_id": "ws1",
            "source_url": "https://cdn.example.com/base.jpg",
            "platform": "instagram",
            "crop_box": None,
        }
        with patch(
            "src.application.functions.image_adapter_function.ImageAdapterFunction.handle",
            return_value={"image_url": "https://cdn/variant.jpg", "method": "smartcrop", "crop_box": None, "model": None},
        ) as handle:
            result = handler(payload, None)

        handle.assert_called_once_with(payload)
        assert result["image_url"] == "https://cdn/variant.jpg"
