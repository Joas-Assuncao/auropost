from __future__ import annotations

from src.application.errors.error_code import ErrorCode
from src.application.errors.http.http_error import HttpError


class BadRequest(HttpError):
    def __init__(self, message: str = "Bad request") -> None:
        super().__init__(
            message=message,
            status_code=400,
            code=ErrorCode.BAD_REQUEST,
        )
