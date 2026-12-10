"""Auth router factory; requires a real shared repository supplied by T09."""
from dataclasses import asdict
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, ConfigDict, Field, StrictStr
from starlette.concurrency import run_in_threadpool

from backend.services.auth_service import origin_is_valid
from backend.services.auth_workflow import (
    AuthError, PublicUser, authenticate, authorize_mutation, login, logout,
)

COOKIE_NAME = "m14_session"


class LoginBody(BaseModel):
    username: StrictStr = Field(min_length=1, max_length=64)
    password: StrictStr = Field(min_length=1, max_length=1024)
    model_config = ConfigDict(extra="forbid")


def create_auth_router(repository_dependency, verifier, *, dummy_hash, app_origin,
                       cookie_secure=True):
    """No default users, storage, password, or insecure role-switching endpoint."""
    if not dummy_hash or not app_origin:
        raise ValueError("A valid dummy Argon2 hash and APP_ORIGIN are required")
    router = APIRouter()

    def error(code, message, status, request):
        return JSONResponse(status_code=status, content={"error": {
            "code": code, "message": message, "fields": [],
            "request_id": getattr(request.state, "request_id", "unknown"),
        }}, headers={"Cache-Control": "no-store"})

    def public_user(user):
        return asdict(PublicUser(user.id, user.username, user.display_name, user.role))

    @router.post("/auth/login")
    async def login_route(request: Request, repo=Depends(repository_dependency)):
        media_type = request.headers.get("content-type", "").split(";", 1)[0].strip().lower()
        if media_type != "application/json":
            return error("UNSUPPORTED_MEDIA_TYPE", "Yêu cầu JSON.", 415, request)
        if not origin_is_valid(request.headers.get("origin"), app_origin):
            return error("CSRF_FAILED", "Origin không hợp lệ.", 403, request)
        try:
            body = LoginBody(**await request.json())
        except (ValueError, TypeError):
            return error("VALIDATION_ERROR", "Thông tin đăng nhập không hợp lệ.", 422, request)
        try:
            result = await run_in_threadpool(
                login, repo, verifier, body.username, body.password,
                datetime.now(timezone.utc), dummy_hash=dummy_hash,
            )
        except AuthError:
            return error("INVALID_CREDENTIALS", "Thông tin đăng nhập không hợp lệ.", 401, request)
        response = JSONResponse(content={
            "user": asdict(result.user), "csrf_token": result.csrf_token,
            "expires_at": result.expires_at.isoformat().replace("+00:00", "Z"),
        }, headers={"Cache-Control": "no-store"})
        response.set_cookie(COOKIE_NAME, result.token, max_age=28800, httponly=True,
                            secure=cookie_secure, samesite="lax", path="/")
        return response

    @router.get("/auth/me")
    def me_route(request: Request, repo=Depends(repository_dependency)):
        try:
            session = authenticate(repo, request.cookies.get(COOKIE_NAME),
                                   datetime.now(timezone.utc))
        except AuthError:
            return error("AUTH_REQUIRED", "Cần đăng nhập.", 401, request)
        return JSONResponse(content={
            "user": public_user(session.user), "csrf_token": session.csrf_token,
            "expires_at": session.expires_at.isoformat().replace("+00:00", "Z"),
        }, headers={"Cache-Control": "no-store"})

    @router.post("/auth/logout", status_code=204)
    def logout_route(request: Request, repo=Depends(repository_dependency)):
        now = datetime.now(timezone.utc)
        try:
            session = authenticate(repo, request.cookies.get(COOKIE_NAME), now)
            authorize_mutation(session, request.headers.get("x-csrf-token"),
                               request.headers.get("origin"), app_origin)
            logout(repo, session, now)
        except AuthError as exc:
            return error(exc.code, "Không được phép thực hiện.", exc.status, request)
        response = Response(status_code=204, headers={"Cache-Control": "no-store"})
        response.delete_cookie(COOKIE_NAME, path="/", secure=cookie_secure,
                               httponly=True, samesite="lax")
        return response

    return router
