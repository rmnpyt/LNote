"""Optional FastAPI glue for services that use FastAPI.

Kept in a separate submodule so the core of `langnote_common` stays framework-free —
importing this module is what pulls FastAPI in, and only services do that.
"""

from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from langnote_common.errors import AppError


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def _handle_app_error(_: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(status_code=exc.status_code, content={"error": exc.to_dict()})
