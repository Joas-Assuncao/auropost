from __future__ import annotations

import base64
import json

import pytest

from src.application.contracts.controller import Response, SyncController
from src.kernel.di.registry import Registry
from src.main.adapters.lambda_http_adapter import lambda_http_adapter


@pytest.fixture
def isolated_registry():
    original = Registry._instance
    Registry._instance = None
    yield Registry.get_instance()
    Registry._instance = original


def _event(body=None, headers=None, is_base64=False) -> dict:
    return {
        "requestContext": {"http": {"method": "POST", "path": "/x"}},
        "rawPath": "/x",
        "headers": headers or {},
        "body": body,
        "isBase64Encoded": is_base64,
        "pathParameters": None,
        "queryStringParameters": None,
    }


def _controller(isolated_registry, make_response):
    class _Controller(SyncController):
        requires_auth = False

        def handle(self, body, params, query, account_id, cookies=None) -> Response:
            return make_response(self.request)

    isolated_registry.register(_Controller)
    return lambda_http_adapter(_Controller)


class TestLambdaHttpAdapterResponses:
    def test_redirect_sets_location_and_empty_body(self, isolated_registry):
        handler = _controller(
            isolated_registry, lambda _: Response.redirect("https://app.test/ok", cookies=["a=1"])
        )

        result = handler(_event(), None)

        assert result["statusCode"] == 302
        assert result["headers"]["Location"] == "https://app.test/ok"
        assert result["body"] == ""
        assert result["cookies"] == ["a=1"]

    def test_custom_headers_merge_over_json_content_type(self, isolated_registry):
        handler = _controller(
            isolated_registry,
            lambda _: Response(status_code=200, body={"ok": True}, headers={"X-Trace": "t1"}),
        )

        result = handler(_event(), None)

        assert result["headers"] == {"Content-Type": "application/json", "X-Trace": "t1"}
        assert json.loads(result["body"]) == {"ok": True}

    def test_raw_body_is_sent_verbatim_with_own_content_type(self, isolated_registry):
        handler = _controller(
            isolated_registry,
            lambda _: Response(
                status_code=200,
                raw_body="# title",
                headers={"Content-Type": "text/markdown", "Content-Disposition": "attachment; filename=x.md"},
            ),
        )

        result = handler(_event(), None)

        assert result["body"] == "# title"
        assert result["headers"]["Content-Type"] == "text/markdown"
        assert result["headers"]["Content-Disposition"] == "attachment; filename=x.md"
        assert "isBase64Encoded" not in result

    def test_base64_response_flag_is_propagated(self, isolated_registry):
        handler = _controller(
            isolated_registry, lambda _: Response(status_code=200, raw_body="AAAA", is_base64=True)
        )

        result = handler(_event(), None)

        assert result["isBase64Encoded"] is True


class TestLambdaHttpAdapterRequests:
    def test_exposes_raw_body_and_lowercase_headers(self, isolated_registry):
        seen = {}

        def capture(request):
            seen["raw"] = request.raw_body
            seen["headers"] = request.headers
            seen["body"] = request.body
            return Response(status_code=200)

        handler = _controller(isolated_registry, capture)

        handler(_event(body='{"a": 1}', headers={"Content-Type": "application/json", "X-Sig": "s"}), None)

        assert seen["raw"] == '{"a": 1}'
        assert seen["headers"] == {"content-type": "application/json", "x-sig": "s"}
        assert seen["body"] == {"a": 1}

    def test_decodes_base64_body_before_parsing(self, isolated_registry):
        seen = {}

        def capture(request):
            seen["raw"] = request.raw_body
            seen["body"] = request.body
            return Response(status_code=200)

        handler = _controller(isolated_registry, capture)
        encoded = base64.b64encode(b'{"k": "v"}').decode()

        handler(_event(body=encoded, is_base64=True), None)

        assert seen["raw"] == '{"k": "v"}'
        assert seen["body"] == {"k": "v"}

    def test_non_json_body_does_not_fail_and_stays_in_raw_body(self, isolated_registry):
        seen = {}

        def capture(request):
            seen["raw"] = request.raw_body
            seen["body"] = request.body
            return Response(status_code=200)

        handler = _controller(isolated_registry, capture)

        result = handler(_event(body="a=1&b=2", headers={"content-type": "application/x-www-form-urlencoded"}), None)

        assert result["statusCode"] == 200
        assert seen["raw"] == "a=1&b=2"
        assert seen["body"] == {}

    def test_invalid_json_with_json_content_type_returns_400(self, isolated_registry):
        handler = _controller(isolated_registry, lambda _: Response(status_code=200))

        result = handler(_event(body="{not json", headers={"content-type": "application/json"}), None)

        assert result["statusCode"] == 400
