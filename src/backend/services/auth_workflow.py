"""Authentication workflow independent of the T09 database and web framework."""
from dataclasses import dataclass
from datetime import datetime
from typing import Protocol

from .auth_service import (
    csrf_is_valid, hash_session_token, new_session, origin_is_valid, session_is_valid,
)


@dataclass(frozen=True)
class User:
    id: int
    username: str
    display_name: str
    role: str
    password_hash: str
    is_active: bool


@dataclass(frozen=True)
class Session:
    user: User
    token_hash: str
    csrf_token: str
    expires_at: datetime
    revoked_at: datetime | None


class AuthRepository(Protocol):
    def find_user(self, username: str) -> User | None: ...
    def find_session(self, token_hash: str) -> Session | None: ...
    def create_session(self, user_id: int, token_hash: str, csrf_token: str,
                       created_at: datetime, expires_at: datetime) -> None: ...
    def revoke_session(self, token_hash: str, now: datetime) -> None: ...


class PasswordVerifier(Protocol):
    def verify(self, password_hash: str, password: str) -> bool: ...


class AuthError(Exception):
    def __init__(self, code: str, status: int):
        self.code = code
        self.status = status
        super().__init__(code)


@dataclass(frozen=True)
class PublicUser:
    id: int
    username: str
    display_name: str
    role: str


@dataclass(frozen=True)
class LoginResult:
    # Only token goes in the HttpOnly cookie. Never log or serialize it in JSON.
    token: str
    csrf_token: str
    expires_at: datetime
    user: PublicUser


class Argon2PasswordVerifier:
    """Argon2id password verification; failed or malformed hashes return False."""

    def verify(self, password_hash: str, password: str) -> bool:
        from argon2 import PasswordHasher, Type, extract_parameters
        from argon2.exceptions import InvalidHashError, VerificationError

        try:
            if extract_parameters(password_hash).type != Type.ID:
                return False
            return PasswordHasher().verify(password_hash, password)
        except (InvalidHashError, VerificationError):
            return False


def login(repo: AuthRepository, verifier: PasswordVerifier, username: str,
          password: str, now: datetime, *, dummy_hash: str) -> LoginResult:
    """Caller validates JSON/origin and serializes only public user fields.

    dummy_hash must be a valid Argon2id hash with the same work factor, for
    absent usernames. The verifier must return False for invalid hashes.
    """
    user = repo.find_user(username)
    verified = verifier.verify(user.password_hash if user else dummy_hash, password)
    if not user or not verified or not user.is_active:
        raise AuthError("INVALID_CREDENTIALS", 401)
    session = new_session(now)
    repo.create_session(user.id, session.token_hash, session.csrf_token,
                        session.created_at, session.expires_at)
    public_user = PublicUser(user.id, user.username, user.display_name, user.role)
    return LoginResult(session.token, session.csrf_token, session.expires_at, public_user)


def authenticate(repo: AuthRepository, token: str | None, now: datetime) -> Session:
    if not isinstance(token, str) or not token:
        raise AuthError("AUTH_REQUIRED", 401)
    session = repo.find_session(hash_session_token(token))
    if not session or not session_is_valid(
        token, session.token_hash, expires_at=session.expires_at, now=now,
        revoked_at=session.revoked_at, user_active=session.user.is_active,
    ):
        raise AuthError("AUTH_REQUIRED", 401)
    return session


def authorize_mutation(session: Session, csrf_token: str | None,
                       origin: str | None, app_origin: str) -> None:
    if not origin_is_valid(origin, app_origin) or not csrf_is_valid(csrf_token, session.csrf_token):
        raise AuthError("CSRF_FAILED", 403)


def require_reviewer(session: Session) -> None:
    if session.user.role != "reviewer":
        raise AuthError("FORBIDDEN", 403)


def logout(repo: AuthRepository, session: Session, now: datetime) -> None:
    repo.revoke_session(session.token_hash, now)
