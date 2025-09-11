from fastapi.exceptions import WebSocketException


class AppException(WebSocketException): ...


class AppWSException(AppException):
    code: int = 1000
    message: str = "App Events exception"

    def __init__(self, message: str | None = None):
        super().__init__(self.code, message or self.message)


class SufflerAlreadyConnectedException(AppWSException):
    message: str = "Sufler already connected"
