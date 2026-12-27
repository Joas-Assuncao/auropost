from __future__ import annotations

from typing import Any

from src.application.errors.application.application_error import ApplicationError
from src.application.errors.error_code import ErrorCode


class CodedError(ApplicationError):
    """Erro de domínio com código estável lido pelo frontend e campos extras no corpo."""

    def __init__(self, status_code: int, code: ErrorCode, message: str, **extra: Any) -> None:
        super().__init__(message=message, code=code, status_code=status_code)
        self.extra = extra
