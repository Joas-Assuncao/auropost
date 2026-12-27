from __future__ import annotations

from src.application.errors.application.application_error import ApplicationError
from src.application.errors.error_code import ErrorCode


class Conflict(ApplicationError):
    def __init__(self, message: str = "Conflict") -> None:
        super().__init__(
            message=message,
            code=ErrorCode.CONFLICT,
            status_code=409,
        )
