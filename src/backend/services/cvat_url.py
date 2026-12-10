"""Backend CVAT URL validation shared by T10/T12.

Đây là bản Python của luật trong ``src/frontend/js/cvat-link.js`` (T07). Module
không gọi mạng và không tải nội dung URL. Route/import phải dùng module này
thay vì tin kết quả từ client.

Giữ đồng bộ reason code và regex với helper JavaScript. Test parity chạy cả
hai bản nếu máy có Node.js.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from typing import Iterable, Mapping
from urllib.parse import parse_qs, urlsplit

DEFAULT_ALLOWED_HOSTS = ("app.cvat.ai",)
MAX_URL_LENGTH = 2048
MAX_SAFE_FRAME = 9_007_199_254_740_991

EMPTY = "EMPTY"
NOT_A_URL = "NOT_A_URL"
TOO_LONG = "TOO_LONG"
UNSUPPORTED_PROTOCOL = "UNSUPPORTED_PROTOCOL"
CREDENTIALS_NOT_ALLOWED = "CREDENTIALS_NOT_ALLOWED"
HOST_NOT_ALLOWED = "HOST_NOT_ALLOWED"
INVALID_PATH = "INVALID_PATH"
MISSING_FRAME = "MISSING_FRAME"
INVALID_FRAME = "INVALID_FRAME"
PLACEHOLDER = "PLACEHOLDER"

TASK_JOB_PATH = re.compile(r"^/tasks/([1-9]\d*)/jobs/([1-9]\d*)/?$")
JOB_ONLY_PATH = re.compile(r"^/jobs/([1-9]\d*)/?$")
FRAME_VALUE = re.compile(r"^\d+$")
PLACEHOLDER_VALUE = re.compile(
    r"^(?:TBD(?:[_\s:-]|$)|PENDING_T07|PLACEHOLDER)", re.IGNORECASE
)

MESSAGES = {
    EMPTY: "Chưa có link CVAT.",
    NOT_A_URL: "Link CVAT không đúng định dạng URL.",
    TOO_LONG: "Link CVAT dài quá giới hạn 2048 ký tự.",
    UNSUPPORTED_PROTOCOL: "Link CVAT chỉ hỗ trợ http hoặc https.",
    CREDENTIALS_NOT_ALLOWED: "Link CVAT không được chứa tên đăng nhập hoặc mật khẩu.",
    HOST_NOT_ALLOWED: "Tên miền CVAT không nằm trong danh sách được phép.",
    INVALID_PATH: (
        "Link phải trỏ tới job CVAT "
        "(dạng /tasks/{task}/jobs/{job} hoặc /jobs/{job})."
    ),
    MISSING_FRAME: "Link CVAT thiếu tham số frame.",
    INVALID_FRAME: "Frame phải là số nguyên không âm.",
    PLACEHOLDER: "Đây là link tạm, chưa phải link CVAT thật.",
}


@dataclass(frozen=True)
class CvatUrlInfo:
    ok: bool
    href: str | None
    host: str | None
    task_id: str | None
    job_id: str | None
    frame: int | None
    reason: str | None
    message: str | None
    label: str


def _fail(reason: str) -> CvatUrlInfo:
    return CvatUrlInfo(
        ok=False,
        href=None,
        host=None,
        task_id=None,
        job_id=None,
        frame=None,
        reason=reason,
        message=MESSAGES[reason],
        label="",
    )


def allowed_hosts_from_env(
    environ: Mapping[str, str] | None = None,
    default: Iterable[str] = DEFAULT_ALLOWED_HOSTS,
) -> tuple[str, ...]:
    """Đọc CVAT_ALLOWED_HOSTS; rỗng/không có thì dùng mặc định."""

    source = os.environ if environ is None else environ
    raw = source.get("CVAT_ALLOWED_HOSTS", "")
    hosts = tuple(
        part.strip().lower() for part in raw.split(",") if part.strip()
    )
    if hosts:
        return hosts
    return tuple(host.strip().lower() for host in default if host.strip())


def _normalize_allowed_hosts(
    allowed_hosts: Iterable[str] | str | None,
) -> set[str]:
    if allowed_hosts is None:
        source: Iterable[str] = DEFAULT_ALLOWED_HOSTS
    elif isinstance(allowed_hosts, str):
        source = allowed_hosts.split(",")
    else:
        source = allowed_hosts

    return {
        str(host).strip().lower()
        for host in source
        if str(host).strip()
    }


def _frame_from_url(parts) -> str | None:
    query = parse_qs(parts.query, keep_blank_values=True)
    if "frame" in query:
        return query["frame"][0]

    fragment = parts.fragment
    if not fragment or "frame=" not in fragment:
        return None

    fragment_query = parse_qs(fragment, keep_blank_values=True)
    if "frame" in fragment_query:
        return fragment_query["frame"][0]

    match = re.search(r"(?:^|[?&])frame=([^&]*)", fragment)
    return match.group(1) if match else None


def parse_cvat_url(
    value: object,
    allowed_hosts: Iterable[str] | str | None = None,
) -> CvatUrlInfo:
    """Kiểm tra cấu trúc link CVAT; không xác nhận job/frame tồn tại thật."""

    text = value.strip() if isinstance(value, str) else ""
    if not text:
        return _fail(EMPTY)

    if len(text) > MAX_URL_LENGTH:
        return _fail(TOO_LONG)

    if PLACEHOLDER_VALUE.match(text):
        return _fail(PLACEHOLDER)

    try:
        parts = urlsplit(text)
    except ValueError:
        return _fail(NOT_A_URL)

    scheme = parts.scheme.lower()
    if not scheme:
        return _fail(NOT_A_URL)

    if scheme not in ("http", "https"):
        return _fail(UNSUPPORTED_PROTOCOL)

    if not parts.netloc:
        return _fail(NOT_A_URL)

    if parts.username or parts.password:
        return _fail(CREDENTIALS_NOT_ALLOWED)

    host = (parts.hostname or "").lower()
    if not host:
        return _fail(NOT_A_URL)

    if host not in _normalize_allowed_hosts(allowed_hosts):
        return _fail(HOST_NOT_ALLOWED)

    task_id = None
    job_id = None
    task_job_match = TASK_JOB_PATH.match(parts.path)
    job_only_match = JOB_ONLY_PATH.match(parts.path)

    if task_job_match:
        task_id = task_job_match.group(1)
        job_id = task_job_match.group(2)
    elif job_only_match:
        job_id = job_only_match.group(1)
    else:
        return _fail(INVALID_PATH)

    frame_value = _frame_from_url(parts)
    if frame_value is None or frame_value == "":
        return _fail(MISSING_FRAME)

    if not FRAME_VALUE.match(frame_value):
        return _fail(INVALID_FRAME)

    frame = int(frame_value)
    if frame > MAX_SAFE_FRAME:
        return _fail(INVALID_FRAME)

    label = (
        f"Task {task_id} · Job {job_id} · Frame {frame}"
        if task_id
        else f"Job {job_id} · Frame {frame}"
    )

    return CvatUrlInfo(
        ok=True,
        href=text,
        host=host,
        task_id=task_id,
        job_id=job_id,
        frame=frame,
        reason=None,
        message=None,
        label=label,
    )


def is_valid_cvat_url(
    value: object,
    allowed_hosts: Iterable[str] | str | None = None,
) -> bool:
    return parse_cvat_url(value, allowed_hosts).ok


def is_cvat_placeholder(value: object) -> bool:
    return isinstance(value, str) and bool(PLACEHOLDER_VALUE.match(value.strip()))


__all__ = [
    "CREDENTIALS_NOT_ALLOWED",
    "CvatUrlInfo",
    "DEFAULT_ALLOWED_HOSTS",
    "EMPTY",
    "HOST_NOT_ALLOWED",
    "INVALID_FRAME",
    "INVALID_PATH",
    "MAX_SAFE_FRAME",
    "MAX_URL_LENGTH",
    "MESSAGES",
    "MISSING_FRAME",
    "NOT_A_URL",
    "PLACEHOLDER",
    "TOO_LONG",
    "UNSUPPORTED_PROTOCOL",
    "allowed_hosts_from_env",
    "is_cvat_placeholder",
    "is_valid_cvat_url",
    "parse_cvat_url",
]
