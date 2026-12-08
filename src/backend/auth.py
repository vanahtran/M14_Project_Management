"""Văn's SQLite/session adapter for Tùng's existing auth workflow.

No review/export repositories or routes are changed or registered here.
"""

import secrets
from datetime import UTC, datetime
from functools import lru_cache
from typing import Annotated

from argon2 import PasswordHasher
from fastapi import APIRouter, Depends, Request
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from .db import get_db, transaction
from .dependencies import configure_auth
from .errors import ApiError
from .models import User, UserSession
from .routes.auth import COOKIE_NAME, create_auth_router
from .services.auth_workflow import (
    Argon2PasswordVerifier,
    AuthError,
    authenticate,
    authorize_mutation,
)
from .services.auth_workflow import (
    Session as AuthSession,
)
from .services.auth_workflow import (
    User as AuthUser,
)


def timestamp(value: datetime) -> str:
    return (
        value.astimezone(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")
    )


def public_auth_user(user: User) -> AuthUser:
    # This internal type includes the hash for password verification, never a DTO.
    return AuthUser(
        user.id,
        user.username,
        user.display_name,
        user.role,
        user.password_hash,
        user.is_active,
    )


class SQLiteAuthRepository:
    def __init__(self, db: Session):
        self.db = db

    def find_user(self, username: str) -> AuthUser | None:
        user = self.db.scalar(select(User).where(User.username == username))
        return public_auth_user(user) if user is not None else None

    def find_session(self, token_hash: str) -> AuthSession | None:
        row = self.db.execute(
            select(UserSession, User)
            .join(User, User.id == UserSession.user_id)
            .where(UserSession.token_hash == token_hash)
        ).first()
        if row is None:
            return None
        session, user = row
        return AuthSession(
            public_auth_user(user),
            session.token_hash,
            session.csrf_token,
            datetime.fromisoformat(session.expires_at),
            datetime.fromisoformat(session.revoked_at) if session.revoked_at else None,
        )

    def create_session(self, user_id, token_hash, csrf_token, created_at, expires_at):
        with transaction(self.db):
            self.db.add(
                UserSession(
                    user_id=user_id,
                    token_hash=token_hash,
                    csrf_token=csrf_token,
                    created_at=timestamp(created_at),
                    expires_at=timestamp(expires_at),
                )
            )

    def revoke_session(self, token_hash, now):
        with transaction(self.db):
            self.db.execute(
                update(UserSession)
                .where(
                    UserSession.token_hash == token_hash,
                    UserSession.revoked_at.is_(None),
                )
                .values(revoked_at=timestamp(now))
            )


def auth_repository(db: Annotated[Session, Depends(get_db)]) -> SQLiteAuthRepository:
    """Also available for Tùng's router factories when he wires review/export."""
    return SQLiteAuthRepository(db)


@lru_cache(maxsize=1)
def dummy_password_hash() -> str:
    # Publicly meaningless hash, same verifier/work factor as provisioned users.
    return PasswordHasher().hash(secrets.token_urlsafe(32))


def install_auth(app) -> None:
    settings = app.state.settings
    if not settings.app_origin:
        return  # No configured origin: preserve T09's fail-closed behavior.

    def resolve_user_id(request: Request, db: Session) -> int:
        try:
            session = authenticate(
                SQLiteAuthRepository(db),
                request.cookies.get(COOKIE_NAME),
                datetime.now(UTC),
            )
        except AuthError as error:
            raise ApiError(error.status, error.code, "Cần đăng nhập hợp lệ.") from error
        request.state.auth_session = session
        return session.user.id

    def require_csrf(request: Request, user: User) -> None:
        session = getattr(request.state, "auth_session", None)
        if session is None or session.user.id != user.id:
            raise ApiError(401, "AUTH_REQUIRED", "Cần đăng nhập hợp lệ.")
        try:
            authorize_mutation(
                session,
                request.headers.get("x-csrf-token"),
                request.headers.get("origin"),
                settings.app_origin,
            )
        except AuthError as error:
            raise ApiError(
                error.status, error.code, "CSRF hoặc Origin không hợp lệ."
            ) from error

    configure_auth(app, resolve_user_id=resolve_user_id, require_csrf=require_csrf)
    router = APIRouter(prefix="/api")
    router.include_router(
        create_auth_router(
            auth_repository,
            Argon2PasswordVerifier(),
            dummy_hash=dummy_password_hash(),
            app_origin=settings.app_origin,
            cookie_secure=settings.cookie_secure,
        )
    )
    app.include_router(router)
