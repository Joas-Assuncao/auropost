"""
Repository — contrato base para repositórios de domínio.

Espelho do Repository.ts: define a interface que todos os repositórios
concretos devem seguir. Não possui lógica — apenas tipagem e documentação
da intenção arquitetural.
"""

from __future__ import annotations

from abc import ABC


class Repository(ABC):
    """
    Classe base para repositórios.

    Repositórios concretos herdam desta classe e recebem a Session
    via injeção de dependência pelo Registry.

    Exemplo:
        @injectable
        class UserRepository(Repository):
            def __init__(self, session: Session) -> None:
                self.session = session

            def find_by_email(self, email: str) -> User | None:
                ...
    """
    pass
