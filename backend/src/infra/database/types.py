from typing import Any

from sqlalchemy import Dialect
from sqlalchemy.types import UserDefinedType


class Vector(UserDefinedType):
    """Tipo personalizado para colunas pgvector.

    Uso nos models:
        caption_embedding: Mapped[list[float] | None] = mapped_column(Vector(1536))
    """

    cache_ok = True

    def __init__(self, dim: int) -> None:
        self.dim = dim

    def get_col_spec(self, **kw: Any) -> str:
        return f"vector({self.dim})"

    def bind_processor(self, dialect: Dialect):  # type: ignore[override]
        def process(value: list[float] | None) -> str | None:
            if value is None:
                return None
            return "[" + ",".join(str(v) for v in value) + "]"

        return process

    def result_processor(self, dialect: Dialect, coltype: Any):  # type: ignore[override]
        def process(value: str | None) -> list[float] | None:
            if value is None:
                return None
            return [float(v) for v in value.strip("[]").split(",")]

        return process
