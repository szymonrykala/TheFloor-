from typing import Any, Dict

from fastapi.exceptions import HTTPException
from typing_extensions import Annotated, Doc


class AppException(HTTPException):
    status_code: int = 404
    detail: str = "Resource not found"

    def __init__(
        self, status_code: int | None = None, detail: Any = None
    ) -> None:
        super().__init__(status_code or self.status_code, detail or self.detail)


class HttpNotFound(AppException):
    status_code: int = 404
    detail: str = "Resource not found"


class HttpForbidden(AppException):
    status_code: int = 403
    detail: str = "Action is forbidden"
