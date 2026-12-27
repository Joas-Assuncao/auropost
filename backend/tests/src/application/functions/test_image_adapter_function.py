from unittest.mock import MagicMock, patch

from src.application.functions.image_adapter_function import ImageAdapterFunction

_MODULE = "src.application.functions.image_adapter_function"


class TestImageAdapterFunction:
    def test_downloads_adapts_and_uploads_variant(self):
        payload = {
            "content_image_id": "img1",
            "content_id": "content1",
            "workspace_id": "ws1",
            "source_url": "https://cdn.example.com/base.jpg",
            "platform": "instagram",
            "crop_box": None,
        }
        mock_response = MagicMock()
        mock_response.__enter__ = MagicMock(return_value=mock_response)
        mock_response.__exit__ = MagicMock(return_value=False)
        mock_response.read.return_value = b"source-bytes"

        with (
            patch(f"{_MODULE}.urllib.request.urlopen", return_value=mock_response),
            patch(f"{_MODULE}.adapt", return_value={"image_bytes": b"final", "method": "smartcrop", "crop_box": None, "model": None}) as mock_adapt,
            patch(f"{_MODULE}.upload_bytes") as mock_upload,
            patch(f"{_MODULE}.S3_IMAGES_BUCKET", "test-bucket"),
            patch(f"{_MODULE}.AWS_REGION", "sa-east-1"),
        ):
            result = ImageAdapterFunction().handle(payload)

        mock_adapt.assert_called_once_with(b"source-bytes", "instagram", None)
        mock_upload.assert_called_once()
        bucket, key, data, content_type = mock_upload.call_args.args
        assert bucket == "test-bucket"
        assert key.startswith("workspaces/ws1/contents/content1/variants/img1_instagram_")
        assert data == b"final"
        assert content_type == "image/jpeg"
        assert result["image_url"] == f"https://test-bucket.s3.sa-east-1.amazonaws.com/{key}"
        assert result["method"] == "smartcrop"
        assert result["model"] is None

    def test_forwards_manual_crop_box(self):
        payload = {
            "content_image_id": "img1",
            "content_id": "content1",
            "workspace_id": "ws1",
            "source_url": "https://cdn.example.com/base.jpg",
            "platform": "instagram",
            "crop_box": {"x": 0, "y": 0, "width": 10, "height": 10},
        }
        mock_response = MagicMock()
        mock_response.__enter__ = MagicMock(return_value=mock_response)
        mock_response.__exit__ = MagicMock(return_value=False)
        mock_response.read.return_value = b"source-bytes"

        with (
            patch(f"{_MODULE}.urllib.request.urlopen", return_value=mock_response),
            patch(f"{_MODULE}.adapt", return_value={"image_bytes": b"x", "method": "manual", "crop_box": payload["crop_box"], "model": None}) as mock_adapt,
            patch(f"{_MODULE}.upload_bytes"),
            patch(f"{_MODULE}.S3_IMAGES_BUCKET", "test-bucket"),
        ):
            result = ImageAdapterFunction().handle(payload)

        mock_adapt.assert_called_once_with(b"source-bytes", "instagram", payload["crop_box"])
        assert result["crop_box"] == payload["crop_box"]

    def test_forwards_outpaint_model(self):
        payload = {
            "content_image_id": "img1",
            "content_id": "content1",
            "workspace_id": "ws1",
            "source_url": "https://cdn.example.com/base.jpg",
            "platform": "instagram",
            "crop_box": None,
        }
        mock_response = MagicMock()
        mock_response.__enter__ = MagicMock(return_value=mock_response)
        mock_response.__exit__ = MagicMock(return_value=False)
        mock_response.read.return_value = b"source-bytes"

        with (
            patch(f"{_MODULE}.urllib.request.urlopen", return_value=mock_response),
            patch(f"{_MODULE}.adapt", return_value={"image_bytes": b"x", "method": "outpaint", "crop_box": None, "model": "gpt-image-1"}),
            patch(f"{_MODULE}.upload_bytes"),
            patch(f"{_MODULE}.S3_IMAGES_BUCKET", "test-bucket"),
        ):
            result = ImageAdapterFunction().handle(payload)

        assert result["model"] == "gpt-image-1"
