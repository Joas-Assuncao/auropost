from __future__ import annotations

from src.application.errors.application.application_error import ApplicationError
from src.application.errors.error_code import ErrorCode


class ResourceNotFound(ApplicationError):
    def __init__(self, message: str = "Resource not found") -> None:
        super().__init__(
            message=message,
            code=ErrorCode.RESOURCE_NOT_FOUND,
            status_code=404,
        )
