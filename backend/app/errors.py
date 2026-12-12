"""Domain error raised when a business rule is violated."""


class BusinessError(Exception):
    """Carries the HTTP status and a user-facing message; mapped to JSON in main.py."""

    def __init__(self, status_code: int, message: str):
        super().__init__(message)
        self.status_code = status_code
        self.message = message
