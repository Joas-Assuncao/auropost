"""
@injectable — decorator que registra uma classe no Registry automaticamente.

Equivalente ao @Injectable() do TS (via reflect-metadata).

Uso:
    @injectable
    class MyService:
        def __init__(self, config: AppConfig) -> None:
            ...

ATENÇÃO: o módulo que contém a classe decorada PRECISA ser importado
(mesmo que como side-effect) antes de Registry.resolve() ser chamado.
O entry point (main/functions/*.py) é responsável por esses imports.
"""

from __future__ import annotations

from typing import TypeVar

from src.kernel.di.registry import Registry

T = TypeVar("T")


def injectable(cls: type[T]) -> type[T]:
    """Registra `cls` no Registry singleton."""
    Registry.get_instance().register(cls)
    return cls
