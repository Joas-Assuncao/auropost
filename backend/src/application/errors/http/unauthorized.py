from __future__ import annotations

from src.application.errors.error_code import ErrorCode
from src.application.errors.http.http_error import HttpError


class Unauthorized(HttpError):
    def __init__(self, message: str = "Unauthorized") -> None:
        super().__init__(
            message=message,
            status_code=401,
            code=ErrorCode.UNAUTHORIZED,
        )
