"""T09/T17 application factory; T10 review and T18 export are wired by Tùng."""

from __future__ import annotations

import logging
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import inspect, text
from sqlalchemy.exc import IntegrityError, OperationalError
from starlette.exceptions import HTTPException

from .auth import install_auth
from .config import Settings
from .db import make_engine, session_factory
from .dependencies import configure_auth
from .errors import ApiError, validation_error
from .integration import install_review_export
from .routes.cases import router
from .routes.releases import router as release_router
from .routes.reuse import router as reuse_router

log = logging.getLogger(__name__)


def error_response(request, error: ApiError):
    return JSONResponse(
        status_code=error.status,
        content={
            "error": {
                "code": error.code,
                "message": error.message,
                "fields": error.fields,
                "request_id": getattr(request.state, "request_id", "unknown"),
            }
        },
    )


class RequestBoundary:
    """Bound actual body bytes, even if Content-Length is missing or incorrect."""

    def __init__(self, app, max_bytes: int):
        self.app, self.max_bytes = app, max_bytes

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        scope.setdefault("state", {})["request_id"] = uuid4().hex
        count = 0

        async def bounded_receive():
            nonlocal count
            message = await receive()
            if message["type"] == "http.request":
                count += len(message.get("body", b""))
                if count > self.max_bytes:
                    raise ApiError(
                        413, "UPLOAD_TOO_LARGE", "Request vượt giới hạn dung lượng."
                    )
            return message

        async def identified_send(message):
            if message["type"] == "http.response.start":
                message.setdefault("headers", []).append(
                    (b"x-request-id", scope["state"]["request_id"].encode())
                )
            await send(message)

        await self.app(scope, bounded_receive, identified_send)


def create_app(
    settings: Settings | None = None, *, resolve_user_id=None, require_csrf=None
) -> FastAPI:
    settings = settings or Settings.from_env()
    app = FastAPI(title="M14 Case API", version="0.1.0")
    app.state.settings = settings
    app.state.engine = make_engine(settings.database_url)
    app.state.session_factory = session_factory(app.state.engine)
    app.state.identity_resolver = None
    app.state.mutation_guard = None
    app.state.capabilities = {
        "reviews": False,
        "releases": True,
        "exports": False,
        "reuse": True,
        "metrics": True,
    }
    if resolve_user_id is not None and require_csrf is not None:
        configure_auth(app, resolve_user_id=resolve_user_id, require_csrf=require_csrf)
    elif resolve_user_id is not None or require_csrf is not None:
        raise ValueError("Configure both identity resolver and CSRF guard.")
    else:
        install_auth(app)
    app.add_middleware(RequestBoundary, max_bytes=settings.max_request_bytes)

    @app.exception_handler(ApiError)
    async def api_error(request: Request, exc: ApiError):
        return error_response(request, exc)

    @app.exception_handler(RequestValidationError)
    async def request_validation(request: Request, exc: RequestValidationError):
        return error_response(request, validation_error(exc))

    @app.exception_handler(HTTPException)
    async def http_error(request: Request, exc: HTTPException):
        code = {
            400: "VALIDATION_ERROR",
            401: "AUTH_REQUIRED",
            403: "FORBIDDEN",
            404: "NOT_FOUND",
            405: "METHOD_NOT_ALLOWED",
        }.get(exc.status_code, "HTTP_ERROR")
        return error_response(
            request, ApiError(exc.status_code, code, "Yêu cầu không hợp lệ.")
        )

    @app.exception_handler(IntegrityError)
    async def integrity_error(request: Request, exc: IntegrityError):
        return error_response(
            request,
            ApiError(
                409, "DUPLICATE_CONFLICT", "Dữ liệu xung đột với ràng buộc lưu trữ."
            ),
        )

    @app.exception_handler(OperationalError)
    @app.exception_handler(OSError)
    async def storage_error(request: Request, exc: Exception):
        log.error(
            "Storage operation failed (request %s)",
            getattr(request.state, "request_id", "unknown"),
        )
        return error_response(
            request,
            ApiError(
                503, "STORAGE_UNAVAILABLE", "Không truy cập được dữ liệu. Hãy thử lại."
            ),
        )

    @app.exception_handler(Exception)
    async def internal_error(request: Request, exc: Exception):
        log.exception("Unhandled request failure")
        return error_response(
            request, ApiError(500, "INTERNAL_ERROR", "Không xử lý được yêu cầu.")
        )

    @app.get("/api/health")
    def health():
        schema = inspect(app.state.engine)
        if not all(
            schema.has_table(name)
            for name in (
                "alembic_version",
                "projects",
                "guideline_releases",
                "release_items",
                "answer_attempts",
                "reuse_events",
            )
        ) or "current_release_id" not in {
            column["name"] for column in schema.get_columns("projects")
        }:
            raise ApiError(
                503,
                "SCHEMA_NOT_READY",
                "Database chưa được migration đủ T09/T17/T20 bằng Alembic.",
            )
        with app.state.engine.connect() as connection:
            revision = connection.scalar(
                text("SELECT version_num FROM alembic_version")
            )
        if not revision:
            raise ApiError(
                503, "SCHEMA_NOT_READY", "Database chưa có migration hợp lệ."
            )
        return {
            "status": "ok",
            "contract_version": "0.1",
            "schema_revision": revision,
            "capabilities": {
                **app.state.capabilities,
                "auth": app.state.identity_resolver is not None
                and app.state.mutation_guard is not None,
            },
        }

    app.include_router(router)
    app.include_router(release_router)
    install_review_export(app)
    app.include_router(reuse_router)

    # The landing page is an entry point; the original index and case UI stay intact.
    frontend = Path(__file__).resolve().parents[1] / "frontend"
    if frontend.is_dir():

        @app.get("/", include_in_schema=False)
        def homepage():
            return FileResponse(frontend / "home.html")

        app.mount("/", StaticFiles(directory=frontend), name="frontend")
    return app


app = create_app()
