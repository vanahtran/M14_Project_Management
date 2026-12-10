"""Auth boundary only. Login/session verification/CSRF implementation belongs to Văn.

An installed resolver verifies the request and returns a persistent user ID.
Without it every protected endpoint fails closed. No X-Role/X-User fallback.
"""

from __future__ import annotations

import inspect
from collections.abc import Callable
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from .db import get_db
from .errors import ApiError
from .models import User

IdentityResolver = Callable[[Request, Session], int]
MutationGuard = Callable[[Request, User], None]


def configure_auth(
    app, *, resolve_user_id: IdentityResolver, require_csrf: MutationGuard
) -> None:
    """Register trusted synchronous adapters, called by Văn's application bootstrap."""
    for callback in (resolve_user_id, require_csrf):
        if (
            not callable(callback)
            or inspect.iscoroutinefunction(callback)
            or inspect.iscoroutinefunction(callback.__call__)
        ):
            raise ValueError("T09 auth adapters must be synchronous callables.")
    app.state.identity_resolver = resolve_user_id
    app.state.mutation_guard = require_csrf


def get_current_user(request: Request, db: Annotated[Session, Depends(get_db)]) -> User:
    resolver = request.app.state.identity_resolver
    if resolver is None:
        raise ApiError(
            401,
            "AUTH_REQUIRED",
            "Chưa có phiên đăng nhập hợp lệ; cần tích hợp auth của Văn.",
        )
    user_id = resolver(request, db)
    user = db.get(User, user_id) if type(user_id) is int and user_id > 0 else None
    if user is None or not user.is_active or user.role not in {"annotator", "reviewer"}:
        raise ApiError(
            401,
            "AUTH_REQUIRED",
            "Phiên đăng nhập không hợp lệ hoặc tài khoản đã bị khóa.",
        )
    return user


def require_csrf(
    request: Request, user: Annotated[User, Depends(get_current_user)]
) -> None:
    guard = request.app.state.mutation_guard
    if guard is None:
        raise ApiError(
            503,
            "AUTH_INTEGRATION_REQUIRED",
            "Chưa tích hợp kiểm CSRF; thao tác ghi đang bị chặn.",
        )
    result = guard(request, user)
    if inspect.isawaitable(result):
        if inspect.iscoroutine(result):
            result.close()
        raise ApiError(
            503,
            "AUTH_INTEGRATION_REQUIRED",
            "CSRF adapter phải đồng bộ và trả None khi hợp lệ.",
        )
    if result is not None:
        raise ApiError(403, "CSRF_FAILED", "Không xác minh được yêu cầu ghi.")


def require_reviewer(user: Annotated[User, Depends(get_current_user)]) -> User:
    if user.role != "reviewer":
        raise ApiError(403, "FORBIDDEN", "Thao tác yêu cầu quyền reviewer.")
    return user
