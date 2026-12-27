"""
HttpError — classe base para erros HTTP (4xx, 5xx).

Espelho do HttpError.ts.
"""

from __future__ import annotations

from src.application.errors.error_code import ErrorCode


class HttpError(Exception):
    def __init__(
        self,
        message: str,
        status_code: int,
        code: ErrorCode,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = code
