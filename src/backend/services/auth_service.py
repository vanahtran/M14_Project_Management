"""Các phép kiểm session thuần; không thay thế auth route và database T09."""

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import secrets

SESSION_TTL = timedelta(hours=8)


@dataclass(frozen=True)
class SessionSecrets:
    token: str
    token_hash: str
    csrf_token: str
    created_at: datetime
    expires_at: datetime


def hash_session_token(token: str) -> str:
    """Hash token ngẫu nhiên trước khi lưu; không dùng cho mật khẩu."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def new_session(now: datetime) -> SessionSecrets:
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("now must be timezone-aware")
    created = now.astimezone(timezone.utc)
    token = secrets.token_urlsafe(32)
    return SessionSecrets(
        token=token,
        token_hash=hash_session_token(token),
        csrf_token=secrets.token_urlsafe(32),
        created_at=created,
        expires_at=created + SESSION_TTL,
    )


def session_is_valid(
    token: object,
    stored_hash: object,
    *,
    expires_at: datetime,
    now: datetime,
    revoked_at: datetime | None,
    user_active: bool,
) -> bool:
    """Chỉ kiểm record đã nạp từ DB; không xử lý cookie, login hay transaction."""
    if not isinstance(token, str) or not token or not isinstance(stored_hash, str):
        return False
    if user_active is not True or revoked_at is not None:
        return False
    if (not isinstance(expires_at, datetime) or not isinstance(now, datetime)
            or expires_at.utcoffset() is None or now.utcoffset() is None):
        return False
    if now >= expires_at:
        return False
    try:
        return hmac.compare_digest(hash_session_token(token), stored_hash)
    except (TypeError, UnicodeError):
        return False


def csrf_is_valid(provided: object, expected: object) -> bool:
    if not isinstance(provided, str) or not isinstance(expected, str):
        return False
    if not provided or not expected:
        return False
    return hmac.compare_digest(provided.encode("utf-8"), expected.encode("utf-8"))


def origin_is_valid(origin: str | None, app_origin: str) -> bool:
    """Origin vắng được phép theo API.md; giá trị có mặt phải khớp cấu hình."""
    return origin is None or (
        isinstance(origin, str) and bool(app_origin) and origin == app_origin
    )
