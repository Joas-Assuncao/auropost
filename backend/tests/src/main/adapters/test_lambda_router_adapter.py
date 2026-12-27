from __future__ import annotations

import json

import pytest

from src.application.contracts.controller import Response, SyncController
from src.kernel.di.registry import Registry
from src.main.adapters.lambda_router_adapter import Route, lambda_router_adapter


@pytest.fixture
def isolated_registry():
    original = Registry._instance
    Registry._instance = None
    yield Registry.get_instance()
    Registry._instance = original


def _event(method: str, path: str) -> dict:
    return {
        "requestContext": {"http": {"method": method, "path": path}},
        "rawPath": path,
        "headers": {},
        "body": None,
        "pathParameters": None,
        "queryStringParameters": None,
    }


class TestLambdaRouterAdapter:
    def test_routes_to_matching_controller_and_extracts_path_params(self, isolated_registry):
        captured_params = {}

        class GetIdeaController(SyncController):
            requires_auth = False

            def handle(self, body, params, query, account_id, cookies=None) -> Response:
                captured_params.update(self.request.params)
                return Response(status_code=200, body={"ok": True})

        isolated_registry.register(GetIdeaController)

        routes = [Route("GET", "/ideas/{idea_id}", GetIdeaController)]
        handler = lambda_router_adapter(routes)

        result = handler(_event("GET", "/ideas/idea-123"), None)

        assert result["statusCode"] == 200
        assert captured_params == {"idea_id": "idea-123"}

    def test_picks_correct_route_among_multiple(self, isolated_registry):
        class ListIdeasController(SyncController):
            requires_auth = False

            def handle(self, body, params, query, account_id, cookies=None) -> Response:
                return Response(status_code=200, body={"kind": "list"})

        class GetIdeaController(SyncController):
            requires_auth = False

            def handle(self, body, params, query, account_id, cookies=None) -> Response:
                return Response(status_code=200, body={"kind": "get"})

        isolated_registry.register(ListIdeasController)
        isolated_registry.register(GetIdeaController)

        routes = [
            Route("GET", "/ideas", ListIdeasController),
            Route("GET", "/ideas/{idea_id}", GetIdeaController),
        ]
        handler = lambda_router_adapter(routes)

        list_result = handler(_event("GET", "/ideas"), None)
        get_result = handler(_event("GET", "/ideas/idea-1"), None)

        assert json.loads(list_result["body"])["kind"] == "list"
        assert json.loads(get_result["body"])["kind"] == "get"

    def test_returns_404_when_no_route_matches(self, isolated_registry):
        routes: list[Route] = []
        handler = lambda_router_adapter(routes)

        result = handler(_event("DELETE", "/ideas/idea-1"), None)

        assert result["statusCode"] == 404

    def test_delegates_to_fallback_when_no_route_matches(self, isolated_registry):
        received = {}

        def fallback(event, context):
            received["path"] = event["rawPath"]
            return {"statusCode": 202, "body": ""}

        handler = lambda_router_adapter([], fallback=fallback)

        result = handler(_event("POST", "/legacy/thing"), None)

        assert result["statusCode"] == 202
        assert received == {"path": "/legacy/thing"}

    def test_does_not_call_fallback_when_route_matches(self, isolated_registry):
        class ListIdeasController(SyncController):
            requires_auth = False

            def handle(self, body, params, query, account_id, cookies=None) -> Response:
                return Response(status_code=200, body={"kind": "list"})

        isolated_registry.register(ListIdeasController)
        calls = []

        def fallback(event, context):
            calls.append(event)
            return {"statusCode": 500, "body": ""}

        handler = lambda_router_adapter([Route("GET", "/ideas", ListIdeasController)], fallback=fallback)

        result = handler(_event("GET", "/ideas"), None)

        assert result["statusCode"] == 200
        assert calls == []

    def test_matches_by_method_not_just_path(self, isolated_registry):
        class CreateIdeaController(SyncController):
            requires_auth = False

            def handle(self, body, params, query, account_id, cookies=None) -> Response:
                return Response(status_code=201, body={"created": True})

        isolated_registry.register(CreateIdeaController)

        routes = [Route("POST", "/ideas", CreateIdeaController)]
        handler = lambda_router_adapter(routes)

        result = handler(_event("GET", "/ideas"), None)
        assert result["statusCode"] == 404

        result = handler(_event("POST", "/ideas"), None)
        assert result["statusCode"] == 201
