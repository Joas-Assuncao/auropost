"""Integração do entrypoint src/main/functions/content/api.py."""

from __future__ import annotations

import json
import uuid
from unittest.mock import MagicMock, patch

from sqlalchemy.orm import Session

from src.application.errors.application.coded_error import CodedError
from src.application.errors.error_code import ErrorCode
from src.application.usecases.content.read_content_usecases import ExportedContent
from src.kernel.di.registry import Registry

Registry.get_instance().register_factory(Session, MagicMock)

with patch("src.infra.database.session.init_session_factory"):
    from src.main.functions.content.api import handler

_USER = str(uuid.uuid4())
_WS = str(uuid.uuid4())
_CONTENT = str(uuid.uuid4())
_PKG = "src.application.usecases.content"


def _event(method: str, path: str, body: dict | None = None, auth: bool = True, query: dict | None = None) -> dict:
    claims = {"custom:db_user_id": _USER, "email": "user@example.com"}
    return {
        "requestContext": {
            "http": {"method": method, "path": path},
            "authorizer": {"jwt": {"claims": claims}} if auth else {},
        },
        "rawPath": path,
        "headers": {"content-type": "application/json"},
        "body": json.dumps(body) if body is not None else None,
        "cookies": [],
        "pathParameters": None,
        "queryStringParameters": query,
    }


class TestContentApi:
    def test_generate_forwards_body_and_email(self):
        with patch(f"{_PKG}.generate_content_usecase.GenerateContentUseCase.execute", return_value={"content_id": "x", "status": "generating"}) as execute:
            result = handler(_event("POST", "/content/generate", {"workspace_id": _WS, "topic": "t", "content_type": "carousel"}), None)

        assert result["statusCode"] == 200
        sent = execute.call_args.args[0]
        assert (sent.workspace_id, sent.slide_count, sent.email, sent.account_id) == (_WS, 5, "user@example.com", _USER)

    def test_generate_validation_error_is_400(self):
        result = handler(_event("POST", "/content/generate", {"workspace_id": _WS, "topic": ""}), None)

        assert result["statusCode"] == 400

    def test_generate_quota_error_keeps_extra_fields(self):
        error = CodedError(402, ErrorCode.QUOTA_EXCEEDED, "quota exceeded", remaining=0, quota=8, is_trial=False)
        with patch(f"{_PKG}.generate_content_usecase.GenerateContentUseCase.execute", side_effect=error):
            result = handler(_event("POST", "/content/generate", {"workspace_id": _WS, "topic": "t"}), None)

        assert result["statusCode"] == 402
        body = json.loads(result["body"])
        assert (body["code"], body["remaining"], body["quota"]) == ("QUOTA_EXCEEDED", 0, 8)

    def test_unauthenticated_is_401(self):
        result = handler(_event("GET", f"/content/{_CONTENT}", auth=False), None)

        assert result["statusCode"] == 401

    def test_image_models_literal_route_wins_over_get_content(self):
        with (
            patch(f"{_PKG}.read_content_usecases.ListImageModelsUseCase.execute", return_value={"options": []}) as models,
            patch(f"{_PKG}.read_content_usecases.GetContentUseCase.execute") as get,
        ):
            result = handler(_event("GET", "/content/image-models"), None)

        assert json.loads(result["body"]) == {"options": []}
        assert models.call_args.args[0].email == "user@example.com"
        get.assert_not_called()

    def test_get_content(self):
        with patch(f"{_PKG}.read_content_usecases.GetContentUseCase.execute", return_value={"id": _CONTENT}) as execute:
            result = handler(_event("GET", f"/content/{_CONTENT}"), None)

        assert result["statusCode"] == 200
        assert execute.call_args.args[0].content_id == _CONTENT

    def test_list_contents_parses_query_and_sets_cache_header(self):
        with patch(f"{_PKG}.read_content_usecases.ListContentsUseCase.execute", return_value={"items": []}) as execute:
            result = handler(_event("GET", f"/workspaces/{_WS}/contents", query={"limit": "10", "cursor": "abc"}), None)

        assert result["headers"]["Cache-Control"] == "private, max-age=300"
        sent = execute.call_args.args[0]
        assert (sent.workspace_id, sent.limit, sent.cursor) == (_WS, 10, "abc")

    def test_list_contents_rejects_limit_above_100(self):
        result = handler(_event("GET", f"/workspaces/{_WS}/contents", query={"limit": "101"}), None)

        assert result["statusCode"] == 400

    def test_export_returns_raw_file(self):
        exported = ExportedContent(text="# hi", mime_type="text/markdown; charset=utf-8", filename="slug.md")
        with patch(f"{_PKG}.read_content_usecases.ExportContentUseCase.execute", return_value=exported) as execute:
            result = handler(_event("GET", f"/content/{_CONTENT}/export", query={"format": "md"}), None)

        assert result["statusCode"] == 200
        assert result["body"] == "# hi"
        assert result["headers"]["Content-Type"] == "text/markdown; charset=utf-8"
        assert result["headers"]["Content-Disposition"] == 'attachment; filename="slug.md"'
        assert execute.call_args.args[0].format == "md"

    def test_export_requires_format(self):
        result = handler(_event("GET", f"/content/{_CONTENT}/export"), None)

        assert result["statusCode"] == 400

    def test_mark_ready(self):
        with patch(f"{_PKG}.mutate_content_usecases.MarkContentReadyUseCase.execute", return_value={"status": "ready"}) as execute:
            result = handler(_event("PATCH", f"/content/{_CONTENT}/ready"), None)

        assert json.loads(result["body"]) == {"status": "ready"}
        assert execute.call_args.args[0].content_id == _CONTENT

    def test_update_forwards_fields(self):
        with patch(f"{_PKG}.mutate_content_usecases.UpdateContentUseCase.execute", return_value={}) as execute:
            result = handler(_event("PATCH", f"/content/{_CONTENT}", {"title": "T", "subject": "S"}), None)

        assert result["statusCode"] == 200
        sent = execute.call_args.args[0]
        assert (sent.title, sent.caption, sent.subject) == ("T", None, "S")

    def test_update_rejects_empty_title(self):
        result = handler(_event("PATCH", f"/content/{_CONTENT}", {"title": ""}), None)

        assert result["statusCode"] == 400

    def test_delete(self):
        with patch(f"{_PKG}.mutate_content_usecases.DeleteContentUseCase.execute", return_value={"id": _CONTENT}):
            result = handler(_event("DELETE", f"/content/{_CONTENT}"), None)

        assert json.loads(result["body"]) == {"id": _CONTENT}

    def test_update_images_forwards_ids_as_strings(self):
        image_id = str(uuid.uuid4())
        with patch(f"{_PKG}.mutate_content_usecases.UpdateImageSelectionUseCase.execute", return_value={"updated": 1}) as execute:
            result = handler(_event("PATCH", f"/content/{_CONTENT}/images", {"selected_ids": [image_id]}), None)

        assert result["statusCode"] == 200
        assert execute.call_args.args[0].selected_ids == [image_id]

    def test_update_images_rejects_two_ids(self):
        result = handler(_event("PATCH", f"/content/{_CONTENT}/images", {"selected_ids": [str(uuid.uuid4()), str(uuid.uuid4())]}), None)

        assert result["statusCode"] == 400

    def test_regenerate_images_forwards_instructions_and_email(self):
        with patch(f"{_PKG}.mutate_content_usecases.RegenerateImagesUseCase.execute", return_value={}) as execute:
            handler(_event("POST", f"/content/{_CONTENT}/images/regenerate", {"instructions": "bluer"}), None)

        sent = execute.call_args.args[0]
        assert (sent.instructions, sent.image_model, sent.email) == ("bluer", None, "user@example.com")

    def test_regenerate_images_accepts_empty_body(self):
        with patch(f"{_PKG}.mutate_content_usecases.RegenerateImagesUseCase.execute", return_value={}):
            result = handler(_event("POST", f"/content/{_CONTENT}/images/regenerate"), None)

        assert result["statusCode"] == 200

    def test_retry_images(self):
        with patch(f"{_PKG}.mutate_content_usecases.RetryImagesUseCase.execute", return_value={"status": "generating"}) as execute:
            result = handler(_event("POST", f"/content/{_CONTENT}/images/retry"), None)

        assert result["statusCode"] == 200
        assert execute.call_args.args[0].content_id == _CONTENT

    def test_image_variant(self):
        image_id = str(uuid.uuid4())
        with patch(f"{_PKG}.mutate_content_usecases.CreateImageVariantUseCase.execute", return_value={"image_url": "u"}) as execute:
            result = handler(_event("POST", f"/content-images/{image_id}/variants", {"platform": "instagram", "crop_box": {"x": 1}}), None)

        assert json.loads(result["body"]) == {"image_url": "u"}
        sent = execute.call_args.args[0]
        assert (sent.content_image_id, sent.platform, sent.crop_box) == (image_id, "instagram", {"x": 1})

    def test_unknown_route_is_404(self):
        result = handler(_event("GET", "/content"), None)

        assert result["statusCode"] == 404
