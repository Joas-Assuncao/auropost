"""
Garante que o Registry.request_scope() isola instâncias entre requests
e que dentro de um scope, factories produzem instância única reutilizada.
"""
from __future__ import annotations

import pytest

from src.kernel.di.registry import Registry


class _FakeSession:
    pass


class _FakeRepo:
    def __init__(self, session: _FakeSession) -> None:
        self.session = session


@pytest.fixture
def isolated_registry():
    """Salva e restaura o singleton — evita poluir testes globais."""
    original = Registry._instance
    Registry._instance = None
    yield Registry.get_instance()
    Registry._instance = original


class TestRequestScope:
    def test_factory_returns_new_instance_between_scopes(self, isolated_registry):
        isolated_registry.register_factory(_FakeSession, lambda: _FakeSession())

        with isolated_registry.request_scope():
            s1 = isolated_registry.resolve(_FakeSession)
        with isolated_registry.request_scope():
            s2 = isolated_registry.resolve(_FakeSession)

        assert s1 is not s2

    def test_factory_reuses_instance_within_same_scope(self, isolated_registry):
        isolated_registry.register_factory(_FakeSession, lambda: _FakeSession())
        isolated_registry.register(_FakeRepo)

        with isolated_registry.request_scope():
            session_direct = isolated_registry.resolve(_FakeSession)
            repo = isolated_registry.resolve(_FakeRepo)

        assert repo.session is session_direct

    def test_two_resolves_within_scope_share_repo_instance(self, isolated_registry):
        isolated_registry.register_factory(_FakeSession, lambda: _FakeSession())
        isolated_registry.register(_FakeRepo)

        with isolated_registry.request_scope():
            r1 = isolated_registry.resolve(_FakeRepo)
            r2 = isolated_registry.resolve(_FakeRepo)

        assert r1 is r2

    def test_repos_across_scopes_receive_different_sessions(self, isolated_registry):
        isolated_registry.register_factory(_FakeSession, lambda: _FakeSession())
        isolated_registry.register(_FakeRepo)

        with isolated_registry.request_scope():
            repo1 = isolated_registry.resolve(_FakeRepo)
        with isolated_registry.request_scope():
            repo2 = isolated_registry.resolve(_FakeRepo)

        assert repo1.session is not repo2.session
