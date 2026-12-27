"""
UnitOfWork — context manager de transação SQLAlchemy.

Espelho do UnitOfWork.ts (TransactWriteCommand do DynamoDB).
Garante commit ao sair do bloco `with` ou rollback em caso de exceção.

Uso em usecase:
    @injectable
    class CreateSomethingUseCase:
        def __init__(self, repo_a: RepoA, repo_b: RepoB, uow: UnitOfWork) -> None:
            ...

        async def execute(self, input) -> None:
            with self.uow as session:
                entity_a = ...
                entity_b = ...
                self.repo_a.save(entity_a)
                self.repo_b.save(entity_b)
            # commit acontece ao sair do with
"""

from __future__ import annotations

from types import TracebackType

from sqlalchemy.orm import Session

from src.kernel.di.injectable import injectable


@injectable
class UnitOfWork:
    def __init__(self, session: Session) -> None:
        self.session = session

    def __enter__(self) -> Session:
        return self.session

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        if exc_type is None:
            self.session.commit()
        else:
            self.session.rollback()
        self.session.close()
