from __future__ import annotations

from src.application.errors.application.application_error import ApplicationError
from src.application.errors.error_code import ErrorCode


class Gone(ApplicationError):
    def __init__(self, message: str = "Resource gone") -> None:
        super().__init__(
            message=message,
            code=ErrorCode.GONE,
            status_code=410,
        )
