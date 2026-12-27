"""
session.py — Engine e SessionLocal (lazy, amigável a cold start).

O engine é criado na PRIMEIRA chamada a get_engine(), não no import.
Isso evita pagar o custo de conexão em Lambdas que nem tocam o banco.

Pool configurado para Lambda:
  pool_size=1, max_overflow=0 → cada instância Lambda usa 1 conexão.
  pool_pre_ping=True          → detecta conexões mortas.

Uso no Repository (via DI):
    # Registry registra Session como factory:
    registry.register_factory(Session, lambda: SessionLocal())

    @injectable
    class UserRepository(Repository):
        def __init__(self, session: Session) -> None:
            self.session = session
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import NullPool

_engine: Engine | None = None
_SessionLocal: sessionmaker[Session] | None = None


def get_engine(database_url: str) -> Engine:
    global _engine
    if _engine is None:
        # NullPool: sem pool de conexões — cada Session abre e fecha sua própria conexão.
        # Correto para Lambda: múltiplas Sessions por request (UserRepo, OrgRepo, UoW)
        # compartilham pool_size=1 causaria deadlock. NullPool elimina o problema.
        _engine = create_engine(
            database_url,
            poolclass=NullPool,
            pool_pre_ping=True,
        )
    return _engine


def init_session_factory(database_url: str) -> None:
    """
    Deve ser chamado uma vez no entry point (main/functions/*.py),
    antes de Registry.resolve() — configura a SessionFactory e
    registra a factory de Session no Registry.

    Exemplo no entry point:
        from src.infra.database.session import init_session_factory
        from src.shared.config.env import DATABASE_URL
        init_session_factory(DATABASE_URL)
    """
    global _SessionLocal
    engine = get_engine(database_url)
    _SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)

    from src.kernel.di.registry import Registry
    Registry.get_instance().register_factory(Session, lambda: _SessionLocal())


def get_session() -> Session:
    """Cria e retorna uma nova Session (para uso fora do DI se necessário)."""
    if _SessionLocal is None:
        raise RuntimeError(
            "SessionFactory não inicializada. "
            "Chame init_session_factory() no entry point antes de resolver dependências."
        )
    return _SessionLocal()


@contextmanager
def session_scope() -> Iterator[Session]:
    """Sessão transacional fora do DI (gateways/webhooks): commit no sucesso, rollback em exceção."""
    session = get_session()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
