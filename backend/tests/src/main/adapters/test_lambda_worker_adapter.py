from __future__ import annotations

import pytest

from src.application.contracts.worker_handler import WorkerHandler
from src.kernel.di.registry import Registry
from src.main.adapters.lambda_worker_adapter import lambda_worker_adapter


@pytest.fixture
def isolated_registry():
    original = Registry._instance
    Registry._instance = None
    yield Registry.get_instance()
    Registry._instance = original


class _FakeSession:
    def __init__(self) -> None:
        self.closed = False
        self.rolled_back = False
        self._in_transaction = True

    def in_transaction(self) -> bool:
        return self._in_transaction

    def rollback(self) -> None:
        self.rolled_back = True
        self._in_transaction = False

    def close(self) -> None:
        self.closed = True


class TestLambdaWorkerAdapter:
    def test_calls_handle_with_event_payload(self, isolated_registry):
        received: dict = {}

        class _Worker(WorkerHandler):
            def handle(self, payload: dict) -> None:
                received.update(payload)

        isolated_registry.register(_Worker)

        handler = lambda_worker_adapter(_Worker)
        handler({"workspace_id": "ws-1"}, None)

        assert received == {"workspace_id": "ws-1"}

    def test_cleans_up_session_after_success(self, isolated_registry):
        session_holder: dict[str, _FakeSession] = {}

        isolated_registry.register_factory(_FakeSession, lambda: _FakeSession())

        class _Worker(WorkerHandler):
            def __init__(self, session: _FakeSession) -> None:
                self.session = session
                session_holder["session"] = session

            def handle(self, payload: dict) -> None:
                pass

        isolated_registry.register(_Worker)

        handler = lambda_worker_adapter(_Worker)
        handler({}, None)

        assert session_holder["session"].rolled_back is True
        assert session_holder["session"].closed is True

    def test_reraises_and_cleans_up_on_exception(self, isolated_registry):
        session_holder: dict[str, _FakeSession] = {}
        isolated_registry.register_factory(_FakeSession, lambda: _FakeSession())

        class _Worker(WorkerHandler):
            def __init__(self, session: _FakeSession) -> None:
                self.session = session
                session_holder["session"] = session

            def handle(self, payload: dict) -> None:
                raise RuntimeError("boom")

        isolated_registry.register(_Worker)

        handler = lambda_worker_adapter(_Worker)
        with pytest.raises(RuntimeError, match="boom"):
            handler({}, None)

        assert session_holder["session"].closed is True

    def test_new_instance_resolved_per_invocation(self, isolated_registry):
        instances = []

        class _Worker(WorkerHandler):
            def __init__(self) -> None:
                instances.append(self)

            def handle(self, payload: dict) -> None:
                pass

        isolated_registry.register(_Worker)

        handler = lambda_worker_adapter(_Worker)
        handler({}, None)
        handler({}, None)

        assert len(instances) == 2
        assert instances[0] is not instances[1]
