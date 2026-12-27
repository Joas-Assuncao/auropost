import io
from unittest.mock import patch

from PIL import Image


def _make_source_jpeg(size: tuple[int, int]) -> bytes:
    img = Image.new("RGB", size, (200, 100, 50))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()


class TestAdapt:
    def test_manual_crop_returns_manual_method_with_no_model(self):
        from src.infra.gateways.image.adapter_service import adapt

        source = _make_source_jpeg((1024, 1024))
        crop_box = {"x": 0, "y": 0, "width": 800, "height": 1000}

        result = adapt(source, "instagram", crop_box=crop_box)

        assert result["method"] == "manual"
        assert result["model"] is None
        assert result["crop_box"] == crop_box

    def test_source_already_at_target_aspect_skips_smartcrop_and_outpaint(self):
        from src.infra.gateways.image.adapter_service import adapt

        # 1024x1280 == 4:5, exactly the instagram target
        source = _make_source_jpeg((1024, 1280))

        with patch("src.infra.gateways.image.adapter_service.crop_to_aspect") as mock_crop, \
             patch("src.infra.gateways.image.adapter_service.outpaint_to_aspect") as mock_outpaint:
            result = adapt(source, "instagram")

        mock_crop.assert_not_called()
        mock_outpaint.assert_not_called()
        assert result["method"] == "smartcrop"
        assert result["crop_box"] is None
        assert result["model"] is None

    def test_source_far_from_target_aspect_with_low_score_uses_outpaint(self):
        from src.infra.gateways.image.adapter_service import adapt

        source = _make_source_jpeg((1024, 1024))

        with patch("src.infra.gateways.image.adapter_service.crop_to_aspect", return_value=(b"cropped", {}, 0.1)), \
             patch("src.infra.gateways.image.adapter_service.outpaint_to_aspect", return_value=b"outpainted") as mock_outpaint:
            result = adapt(source, "instagram")

        mock_outpaint.assert_called_once()
        assert result["method"] == "outpaint"
        assert result["model"] == "gpt-image-1"
        assert result["image_bytes"] == b"outpainted"

    def test_source_far_from_target_aspect_with_high_score_uses_smartcrop(self):
        from src.infra.gateways.image.adapter_service import adapt

        source = _make_source_jpeg((1024, 1024))
        box = {"x": 0, "y": 0, "width": 800, "height": 1000}

        with patch("src.infra.gateways.image.adapter_service.crop_to_aspect", return_value=(b"cropped", box, 0.9)), \
             patch("src.infra.gateways.image.adapter_service.outpaint_to_aspect") as mock_outpaint:
            result = adapt(source, "instagram")

        mock_outpaint.assert_not_called()
        assert result["method"] == "smartcrop"
        assert result["model"] is None
        assert result["crop_box"] == box
