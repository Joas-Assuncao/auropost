from __future__ import annotations

from src.application.errors.application.application_error import ApplicationError
from src.application.errors.error_code import ErrorCode


class EmailAlreadyInUse(ApplicationError):
    def __init__(self, message: str = "Email already in use") -> None:
        super().__init__(
            message=message,
            code=ErrorCode.EMAIL_ALREADY_IN_USE,
            status_code=409,
        )
