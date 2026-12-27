from __future__ import annotations

import io
import json
import uuid
from unittest.mock import MagicMock, patch

import pytest
from PIL import Image

from src.application.workers.analysis_worker import AnalysisWorkerHandler
from src.infra.gateways.webscrape.base import SiteSnapshot

_MODULE = "src.application.workers.analysis_worker"


def _make_workspace(logo_url=None):
    ws = MagicMock()
    ws.id = uuid.uuid4()
    ws.industry = "padaria"
    ws.name = "Sol Nascente"
    ws.logo_url = logo_url
    return ws


def _make_profile(color_palette=None, business_description=None, products_services=None):
    profile = MagicMock()
    profile.ai_generated_fields = {}
    profile.color_palette = color_palette
    profile.business_description = business_description
    profile.products_services = products_services
    profile.logo_status = None
    return profile


def _build_uow(workspace, profile):
    session = MagicMock()

    def _query(model):
        q = MagicMock()
        name = getattr(model, "__name__", "")
        if name == "Workspace":
            q.filter.return_value.first.return_value = workspace
        elif name == "OnboardingProfile":
            q.filter.return_value.first.return_value = profile
        return q

    session.query.side_effect = _query
    uow = MagicMock()
    uow.__enter__ = MagicMock(return_value=session)
    uow.__exit__ = MagicMock(return_value=False)
    return uow


def _llm_response(**overrides):
    payload = {
        "voice_tones": ["acolhedor", "artesanal"],
        "visual_style": "rustico, quente",
        "positioning": "Padaria de bairro tradicional",
        "approved_vocabulary": ["artesanal"],
        "forbidden_terms": [],
        "color_palette": ["#D4A017", "#7A5230"],
        "business_description": "Padaria artesanal de bairro",
        "products_services": "Pães, bolos, café",
    }
    payload.update(overrides)
    return json.dumps(payload)


def _png_bytes(size=(200, 200), color=(212, 160, 23)):
    buffer = io.BytesIO()
    Image.new("RGB", size, color).save(buffer, format="PNG")
    return buffer.getvalue()


class TestAnalysisWorkerHandler:
    def test_scraper_failure_still_completes_analysis(self):
        workspace_id = uuid.uuid4()
        workspace = _make_workspace()
        workspace.id = workspace_id
        profile = _make_profile()
        uow = _build_uow(workspace, profile)

        mock_provider = MagicMock()
        mock_provider.generate_content.return_value = _llm_response()

        mock_scraper = MagicMock()
        mock_scraper.fetch.side_effect = RuntimeError("connection refused")

        with (
            patch(f"{_MODULE}.get_ai_provider", return_value=mock_provider),
            patch(f"{_MODULE}.get_site_scraper", return_value=mock_scraper),
        ):
            AnalysisWorkerHandler(uow).handle({"workspace_id": str(workspace_id), "site_url": "https://solnascente.com.br"})

        assert profile.analysis_status == "done"
        assert profile.voice_tones == ["acolhedor", "artesanal"]

    def test_logo_not_overwritten_when_workspace_already_has_one(self):
        workspace_id = uuid.uuid4()
        workspace = _make_workspace(logo_url="https://bucket.s3.amazonaws.com/existing.png")
        workspace.id = workspace_id
        profile = _make_profile()
        uow = _build_uow(workspace, profile)

        mock_provider = MagicMock()
        mock_provider.generate_content.return_value = _llm_response()

        mock_scraper = MagicMock()
        mock_scraper.fetch.return_value = SiteSnapshot(logo_candidate_url="https://solnascente.com.br/logo.png")

        with (
            patch(f"{_MODULE}.get_ai_provider", return_value=mock_provider),
            patch(f"{_MODULE}.get_site_scraper", return_value=mock_scraper),
            patch(f"{_MODULE}.upload_logo_bytes") as mock_upload,
            patch(f"{_MODULE}.dispatch_logo_describe") as mock_dispatch,
        ):
            AnalysisWorkerHandler(uow).handle({"workspace_id": str(workspace_id), "site_url": "https://solnascente.com.br"})

        mock_upload.assert_not_called()
        mock_dispatch.assert_not_called()
        assert workspace.logo_url == "https://bucket.s3.amazonaws.com/existing.png"

    def test_logo_adopted_when_workspace_has_none(self):
        workspace_id = uuid.uuid4()
        workspace = _make_workspace(logo_url=None)
        workspace.id = workspace_id
        profile = _make_profile()
        uow = _build_uow(workspace, profile)

        mock_provider = MagicMock()
        mock_provider.generate_content.return_value = _llm_response()

        mock_scraper = MagicMock()
        mock_scraper.fetch.return_value = SiteSnapshot(logo_candidate_url="https://solnascente.com.br/logo.png")
        mock_scraper.fetch_binary.return_value = (_png_bytes(), "image/png")

        with (
            patch(f"{_MODULE}.get_ai_provider", return_value=mock_provider),
            patch(f"{_MODULE}.get_site_scraper", return_value=mock_scraper),
            patch(f"{_MODULE}.upload_logo_bytes", return_value="https://bucket.s3.amazonaws.com/new.png") as mock_upload,
            patch(f"{_MODULE}.dispatch_logo_describe") as mock_dispatch,
        ):
            AnalysisWorkerHandler(uow).handle({"workspace_id": str(workspace_id), "site_url": "https://solnascente.com.br"})

        mock_upload.assert_called_once()
        mock_dispatch.assert_called_once_with(str(workspace_id), "https://bucket.s3.amazonaws.com/new.png")
        assert workspace.logo_url == "https://bucket.s3.amazonaws.com/new.png"
        assert profile.logo_status == "processing"
        assert profile.ai_generated_fields.get("logo_url") is True

    def test_tiny_logo_candidate_is_rejected(self):
        workspace_id = uuid.uuid4()
        workspace = _make_workspace(logo_url=None)
        workspace.id = workspace_id
        profile = _make_profile()
        uow = _build_uow(workspace, profile)

        mock_provider = MagicMock()
        mock_provider.generate_content.return_value = _llm_response()

        mock_scraper = MagicMock()
        mock_scraper.fetch.return_value = SiteSnapshot(logo_candidate_url="https://solnascente.com.br/favicon.ico")
        mock_scraper.fetch_binary.return_value = (_png_bytes(size=(16, 16)), "image/png")

        with (
            patch(f"{_MODULE}.get_ai_provider", return_value=mock_provider),
            patch(f"{_MODULE}.get_site_scraper", return_value=mock_scraper),
            patch(f"{_MODULE}.upload_logo_bytes") as mock_upload,
            patch(f"{_MODULE}.dispatch_logo_describe") as mock_dispatch,
        ):
            AnalysisWorkerHandler(uow).handle({"workspace_id": str(workspace_id), "site_url": "https://solnascente.com.br"})

        mock_upload.assert_not_called()
        mock_dispatch.assert_not_called()
        assert workspace.logo_url is None

    def test_color_palette_preserved_when_already_set(self):
        workspace_id = uuid.uuid4()
        workspace = _make_workspace()
        workspace.id = workspace_id
        profile = _make_profile(color_palette=["#111111"])
        uow = _build_uow(workspace, profile)

        mock_provider = MagicMock()
        mock_provider.generate_content.return_value = _llm_response(color_palette=["#222222"])

        mock_scraper = MagicMock()
        mock_scraper.fetch.return_value = SiteSnapshot()

        with (
            patch(f"{_MODULE}.get_ai_provider", return_value=mock_provider),
            patch(f"{_MODULE}.get_site_scraper", return_value=mock_scraper),
        ):
            AnalysisWorkerHandler(uow).handle({"workspace_id": str(workspace_id), "site_url": "https://solnascente.com.br"})

        assert profile.color_palette == ["#111111"]

    def test_invalid_hex_colors_are_discarded(self):
        workspace_id = uuid.uuid4()
        workspace = _make_workspace()
        workspace.id = workspace_id
        profile = _make_profile(color_palette=None)
        uow = _build_uow(workspace, profile)

        mock_provider = MagicMock()
        mock_provider.generate_content.return_value = _llm_response(color_palette=["not-a-color", "#zzzzzz", "#D4A017"])

        mock_scraper = MagicMock()
        mock_scraper.fetch.return_value = SiteSnapshot()

        with (
            patch(f"{_MODULE}.get_ai_provider", return_value=mock_provider),
            patch(f"{_MODULE}.get_site_scraper", return_value=mock_scraper),
        ):
            AnalysisWorkerHandler(uow).handle({"workspace_id": str(workspace_id), "site_url": "https://solnascente.com.br"})

        assert profile.color_palette == ["#D4A017"]

    def test_no_site_url_skips_scraping_entirely(self):
        workspace_id = uuid.uuid4()
        workspace = _make_workspace()
        workspace.id = workspace_id
        profile = _make_profile()
        uow = _build_uow(workspace, profile)

        mock_provider = MagicMock()
        mock_provider.generate_content.return_value = _llm_response()

        mock_scraper = MagicMock()

        with (
            patch(f"{_MODULE}.get_ai_provider", return_value=mock_provider),
            patch(f"{_MODULE}.get_site_scraper", return_value=mock_scraper),
        ):
            AnalysisWorkerHandler(uow).handle({"workspace_id": str(workspace_id), "site_url": None})

        mock_scraper.fetch.assert_not_called()
        assert profile.analysis_status == "done"

    def test_llm_failure_marks_analysis_failed(self):
        workspace_id = uuid.uuid4()
        workspace = _make_workspace()
        workspace.id = workspace_id
        profile = _make_profile()
        uow = _build_uow(workspace, profile)

        mock_provider = MagicMock()
        mock_provider.generate_content.side_effect = RuntimeError("LLM down")

        mock_scraper = MagicMock()
        mock_scraper.fetch.return_value = SiteSnapshot()

        with (
            patch(f"{_MODULE}.get_ai_provider", return_value=mock_provider),
            patch(f"{_MODULE}.get_site_scraper", return_value=mock_scraper),
        ):
            AnalysisWorkerHandler(uow).handle({"workspace_id": str(workspace_id), "site_url": "https://solnascente.com.br"})

        assert profile.analysis_status == "failed"


class TestValidateLogoImage:
    def test_accepts_valid_png_above_min_dimension(self):
        from src.application.workers.analysis_worker import _validate_logo_image

        result = _validate_logo_image(_png_bytes(), "image/png")

        assert result is not None
        _, content_type = result
        assert content_type == "image/png"

    def test_rejects_tiny_dimensions(self):
        from src.application.workers.analysis_worker import _validate_logo_image

        assert _validate_logo_image(_png_bytes(size=(16, 16)), "image/png") is None

    def test_rejects_corrupted_bytes(self):
        from src.application.workers.analysis_worker import _validate_logo_image

        assert _validate_logo_image(b"not-an-image", "image/png") is None

    def test_converts_disallowed_format_to_png(self):
        from src.application.workers.analysis_worker import _validate_logo_image

        buffer = io.BytesIO()
        Image.new("RGB", (100, 100), (10, 20, 30)).save(buffer, format="WEBP")

        result = _validate_logo_image(buffer.getvalue(), "image/webp")

        assert result is not None
        _, content_type = result
        assert content_type == "image/png"


class TestDominantColorsFromLogo:
    def test_extracts_saturated_color_from_solid_image(self):
        from src.application.workers.analysis_worker import _dominant_colors_from_logo

        colors = _dominant_colors_from_logo(_png_bytes(color=(212, 160, 23)))

        assert len(colors) >= 1
        assert colors[0].startswith("#")

    def test_returns_empty_list_for_corrupted_bytes(self):
        from src.application.workers.analysis_worker import _dominant_colors_from_logo

        assert _dominant_colors_from_logo(b"garbage") == []


class TestUploadLogoBytes:
    def test_uploads_and_returns_public_url(self):
        from src.application.workers.analysis_worker import upload_logo_bytes

        with (
            patch(f"{_MODULE}.LOGO_BUCKET", "test-bucket"),
            patch(f"{_MODULE}.AWS_REGION", "sa-east-1"),
            patch("src.infra.gateways.storage.s3_object_store.upload_bytes") as mock_upload,
        ):
            url = upload_logo_bytes("ws-1", b"fake-png-bytes", "image/png")

        mock_upload.assert_called_once()
        bucket, key, data, content_type = mock_upload.call_args.args
        assert bucket == "test-bucket"
        assert key.startswith("logos/ws-1/")
        assert key.endswith(".png")
        assert content_type == "image/png"
        assert url == f"https://test-bucket.s3.sa-east-1.amazonaws.com/{key}"

    def test_rejects_disallowed_content_type(self):
        from src.application.workers.analysis_worker import upload_logo_bytes

        with patch(f"{_MODULE}.LOGO_BUCKET", "test-bucket"), pytest.raises(ValueError, match="not allowed"):
            upload_logo_bytes("ws-1", b"data", "image/webp")

    def test_rejects_oversized_payload(self):
        from src.application.workers.analysis_worker import (
            _MAX_LOGO_BYTES,
            upload_logo_bytes,
        )

        with patch(f"{_MODULE}.LOGO_BUCKET", "test-bucket"), pytest.raises(ValueError, match="exceeds max"):
            upload_logo_bytes("ws-1", b"a" * (_MAX_LOGO_BYTES + 1), "image/png")

    def test_raises_when_bucket_not_configured(self):
        from src.application.workers.analysis_worker import upload_logo_bytes

        with patch(f"{_MODULE}.LOGO_BUCKET", ""), pytest.raises(ValueError, match="not configured"):
            upload_logo_bytes("ws-1", b"data", "image/png")
