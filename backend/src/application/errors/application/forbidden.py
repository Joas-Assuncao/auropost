from __future__ import annotations

from src.application.errors.application.application_error import ApplicationError
from src.application.errors.error_code import ErrorCode


class Forbidden(ApplicationError):
    def __init__(self, message: str = "Access denied") -> None:
        super().__init__(
            message=message,
            code=ErrorCode.FORBIDDEN,
            status_code=403,
        )
