from __future__ import annotations

import pytest

from src.application.contracts.function_handler import FunctionHandler
from src.kernel.di.registry import Registry
from src.main.adapters.lambda_function_adapter import lambda_function_adapter


@pytest.fixture
def isolated_registry():
    original = Registry._instance
    Registry._instance = None
    yield Registry.get_instance()
    Registry._instance = original


class _FakeSession:
    def __init__(self) -> None:
        self.closed = False

    def in_transaction(self) -> bool:
        return False

    def rollback(self) -> None:
        pass

    def close(self) -> None:
        self.closed = True


class TestLambdaFunctionAdapter:
    def test_returns_handle_result_as_payload(self, isolated_registry):
        class _Function(FunctionHandler):
            def handle(self, payload: dict) -> dict:
                return {"echo": payload["value"]}

        isolated_registry.register(_Function)
        handler = lambda_function_adapter(_Function)

        result = handler({"value": 42}, None)

        assert result == {"echo": 42}

    def test_reraises_and_cleans_up_on_exception(self, isolated_registry):
        holder: dict[str, _FakeSession] = {}
        isolated_registry.register_factory(_FakeSession, lambda: _FakeSession())

        class _Function(FunctionHandler):
            def __init__(self, session: _FakeSession) -> None:
                holder["session"] = session

            def handle(self, payload: dict) -> dict:
                raise ValueError("bad input")

        isolated_registry.register(_Function)
        handler = lambda_function_adapter(_Function)

        with pytest.raises(ValueError, match="bad input"):
            handler({}, None)

        assert holder["session"].closed is True
