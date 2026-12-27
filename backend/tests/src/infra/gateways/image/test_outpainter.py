import base64
import io
from unittest.mock import MagicMock, patch

import pytest
from PIL import Image


def _make_source_jpeg(size=(1024, 1024)) -> bytes:
    img = Image.new("RGB", size, (200, 100, 50))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()


def _make_openai_response_b64(size=(1024, 1536)) -> str:
    img = Image.new("RGB", size, (255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode()


class TestOutpaintToAspect:
    def test_returns_jpeg_cropped_to_target_aspect(self):
        from src.infra.gateways.image.outpainter import outpaint_to_aspect

        mock_response = MagicMock()
        mock_response.data = [MagicMock(b64_json=_make_openai_response_b64())]

        mock_client = MagicMock()
        mock_client.images.edit.return_value = mock_response

        with patch("src.infra.gateways.image.outpainter._get_client", return_value=mock_client):
            result_bytes = outpaint_to_aspect(_make_source_jpeg(), "instagram")

        result = Image.open(io.BytesIO(result_bytes))
        assert result.format == "JPEG"
        assert abs(result.width / result.height - 4 / 5) < 0.01

    def test_mask_preserves_original_image_region_and_regenerates_bands(self):
        from src.infra.gateways.image.outpainter import outpaint_to_aspect

        mock_response = MagicMock()
        mock_response.data = [MagicMock(b64_json=_make_openai_response_b64())]

        mock_client = MagicMock()
        mock_client.images.edit.return_value = mock_response

        with patch("src.infra.gateways.image.outpainter._get_client", return_value=mock_client):
            outpaint_to_aspect(_make_source_jpeg(), "instagram")

        _, kwargs = mock_client.images.edit.call_args
        mask_buf = kwargs["mask"]
        mask_buf.seek(0)
        mask = Image.open(mask_buf)

        canvas_w, canvas_h = mask.size
        center_pixel = mask.getpixel((canvas_w // 2, canvas_h // 2))
        band_pixel = mask.getpixel((canvas_w // 2, 5))

        assert center_pixel[3] == 255
        assert band_pixel[3] == 0

    def test_forwards_low_quality_to_openai_edit_by_default(self):
        from src.infra.gateways.image.outpainter import outpaint_to_aspect

        mock_response = MagicMock()
        mock_response.data = [MagicMock(b64_json=_make_openai_response_b64())]

        mock_client = MagicMock()
        mock_client.images.edit.return_value = mock_response

        with patch("src.infra.gateways.image.outpainter._get_client", return_value=mock_client):
            outpaint_to_aspect(_make_source_jpeg(), "instagram")

        _, kwargs = mock_client.images.edit.call_args
        assert kwargs["quality"] == "low"

    def test_raises_when_openai_ignores_requested_size(self):
        from src.infra.gateways.image.outpainter import outpaint_to_aspect

        mock_response = MagicMock()
        mock_response.data = [MagicMock(b64_json=_make_openai_response_b64(size=(1024, 1024)))]

        mock_client = MagicMock()
        mock_client.images.edit.return_value = mock_response

        with patch("src.infra.gateways.image.outpainter._get_client", return_value=mock_client), pytest.raises(RuntimeError, match="unexpected size"):
            outpaint_to_aspect(_make_source_jpeg(), "instagram")
