"""A small, framework-agnostic error hierarchy.

Services raise these from the domain/service layers. A single FastAPI exception
handler (registered in each service's main.py) maps them to HTTP responses, so
business code never imports `fastapi.HTTPException`.
"""

from __future__ import annotations


class AppError(Exception):
    """Base for all expected application errors.

    `status_code` is advisory: the HTTP edge decides how to render it, but keeping
    it here lets the mapping stay a one-liner.
    """

    status_code: int = 400
    code: str = "app_error"

    def __init__(self, message: str | None = None, *, code: str | None = None) -> None:
        self.message = message or self.__class__.__name__
        if code:
            self.code = code
        super().__init__(self.message)

    def to_dict(self) -> dict[str, str]:
        return {"code": self.code, "message": self.message}


class UnauthorizedError(AppError):
    status_code = 401
    code = "unauthorized"


class ForbiddenError(AppError):
    status_code = 403
    code = "forbidden"


class NotFoundError(AppError):
    status_code = 404
    code = "not_found"


class ValidationFailedError(AppError):
    status_code = 422
    code = "validation_failed"


class PremiumRequiredError(ForbiddenError):
    """Raised when a free user requests a premium-only AI feature."""

    code = "premium_required"

    def __init__(self, message: str = "This feature requires a premium subscription.") -> None:
        super().__init__(message)
