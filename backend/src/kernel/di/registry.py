"""
Registry — Dependency Injection container.

Singleton que registra classes e resolve recursivamente suas dependências
via introspecção de type hints.

Request scope:
- O adapter envolve cada request num `with registry.request_scope():` block.
- Dentro do bloco, `resolve()` mantém um cache `{type: instance}` — instâncias
  são reusadas dentro da árvore de DI (UoW e Repositories recebem a MESMA
  Session, por exemplo).
- Ao sair do bloco, o cache é descartado. Próxima request resolve tudo do zero,
  inclusive nova Session via factory.
- Após o bloco, o adapter pode inspecionar `scoped_instances()` (snapshot do
  cache que estava ativo) para limpeza adicional — fechar Session pendente, etc.

Uso:
    with Registry.get_instance().request_scope() as scope:
        controller = Registry.get_instance().resolve(MyController)
        # ... usar controller ...
    # instâncias do cache descartadas; scope.instances tem snapshot final
"""

from __future__ import annotations

import threading
import typing
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Any, TypeVar

T = TypeVar("T")


@dataclass
class RequestScope:
    """Snapshot do cache de instâncias criadas durante uma request."""
    instances: dict[type, Any] = field(default_factory=dict)


class Registry:
    _instance: Registry | None = None

    def __init__(self) -> None:
        self._providers: dict[type, type] = {}
        self._factories: dict[type, Callable[[], Any]] = {}
        self._scope = threading.local()

    @classmethod
    def get_instance(cls) -> Registry:
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    # ------------------------------------------------------------------ #
    #  Registro                                                            #
    # ------------------------------------------------------------------ #

    def register(self, impl: type) -> None:
        """Registra uma classe para DI automática (chamado pelo @injectable)."""
        if impl in self._providers:
            raise RuntimeError(
                f'"{impl.__name__}" já está registrado no Registry. '
                "Verifique se @injectable está sendo aplicado mais de uma vez."
            )
        self._providers[impl] = impl

    def register_factory(self, key: type, factory: Callable[[], Any]) -> None:
        """Factory para tipos com instância nova por request (ex: Session)."""
        self._factories[key] = factory

    # ------------------------------------------------------------------ #
    #  Request scope                                                       #
    # ------------------------------------------------------------------ #

    @contextmanager
    def request_scope(self) -> Iterator[RequestScope]:
        """
        Context manager que ativa cache de instâncias para a duração da request.

        Reentrante: scopes aninhados compartilham o mesmo cache (subresolves).
        Apenas o scope mais externo descarta o cache ao sair.
        """
        existing = getattr(self._scope, "current", None)
        if existing is not None:
            yield existing
            return

        scope = RequestScope()
        self._scope.current = scope
        try:
            yield scope
        finally:
            self._scope.current = None

    # ------------------------------------------------------------------ #
    #  Resolução                                                           #
    # ------------------------------------------------------------------ #

    def resolve(self, impl: type[T]) -> T:
        """
        Resolve recursivamente as dependências de `impl`.

        Se estiver dentro de um `request_scope()`, instâncias são cacheadas
        e reusadas. Fora do scope, cada chamada cria instâncias novas.
        """
        scope: RequestScope | None = getattr(self._scope, "current", None)

        if scope is not None and impl in scope.instances:
            return scope.instances[impl]  # type: ignore[return-value]

        if impl in self._factories:
            instance = self._factories[impl]()
        elif impl in self._providers:
            hints = typing.get_type_hints(impl.__init__)
            hints.pop("return", None)
            deps = [self.resolve(dep_type) for dep_type in hints.values()]
            instance = impl(*deps)
        else:
            raise RuntimeError(
                f'"{impl.__name__}" não está registrado no Registry. '
                "Certifique-se de que o módulo que contém @injectable foi importado."
            )

        if scope is not None:
            scope.instances[impl] = instance
        return instance  # type: ignore[return-value]
