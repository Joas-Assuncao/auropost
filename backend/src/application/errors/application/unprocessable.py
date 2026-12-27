from __future__ import annotations

from src.application.errors.application.application_error import ApplicationError
from src.application.errors.error_code import ErrorCode


class Unprocessable(ApplicationError):
    def __init__(self, message: str = "Unprocessable entity") -> None:
        super().__init__(
            message=message,
            code=ErrorCode.UNPROCESSABLE_ENTITY,
            status_code=422,
        )
