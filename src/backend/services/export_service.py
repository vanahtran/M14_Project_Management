"""T18 - render Markdown export from an immutable release snapshot.

Module này chỉ đọc dữ liệu ``ReleaseDetail`` đã có (dict) và sinh Markdown.
Không query database, không gọi mạng, không lấy case hiện tại. Nhờ vậy cùng
một snapshot luôn cho cùng một file, kể cả sau khi case bị sửa hoặc release
mới hơn ra đời.

Route T18 khi T17 bàn giao sẽ:

1. Nạp release + items đã publish.
2. Gọi ``render_release_markdown()``.
3. Kiểm từng ``AttachmentRef`` với bytes/hash thật; thiếu hoặc sai hash thì
   trả 409 ``SNAPSHOT_SOURCE_MISSING``, không xuất tài liệu thiếu ảnh.
4. Trả file .md với ``Content-Type: text/markdown; charset=utf-8``.

PDF chưa triển khai trong module này: cần chốt engine/font tiếng Việt với Minh
và thêm dependency, xem ``docs/T18_EXPORT_CONTRACT.md``.
"""

from __future__ import annotations

import hashlib
import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from urllib.parse import quote

from backend.services.cvat_url import parse_cvat_url

SCHEMA_VERSION = 1

ERR_NOT_PUBLISHED = "RELEASE_NOT_PUBLISHED"
ERR_SNAPSHOT_INVALID = "SNAPSHOT_INVALID"
ERR_SNAPSHOT_SOURCE_MISSING = "SNAPSHOT_SOURCE_MISSING"
ERR_EXPORT_UNAVAILABLE = "EXPORT_UNAVAILABLE"

HTTP_CONFLICT = 409
HTTP_UNPROCESSABLE = 422

CONTENT_TYPE_MARKDOWN = "text/markdown; charset=utf-8"

MAX_TEXT_LENGTH = 20_000
MAX_GUIDELINE_LENGTH = 1_000_000
MAX_ATTACHMENTS_PER_CASE = 5

_SAFE_FILENAME = re.compile(r"[^A-Za-z0-9._-]+")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_INLINE_ESCAPE = re.compile(r"([\\`*_{}\[\]<>|#])")
_HTML_TAG = re.compile(r"<[^>]*>")
_LINE_START = re.compile(r"^(\s{0,3})([-+])(\s+)")
_NUMBERED_START = re.compile(r"^(\s{0,3})(\d+)([.)])(\s+)")


class ExportError(Exception):
    """Lỗi export có mã ổn định để route map sang HTTP."""

    def __init__(self, code: str, message: str, http_status: int) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.http_status = http_status

    def as_dict(self) -> dict[str, str]:
        return {"code": self.code, "message": self.message}


@dataclass(frozen=True)
class AttachmentRef:
    """Ảnh mà route phải kiểm với bytes/hash trước khi trả file."""

    id: int
    sha256: str
    filename: str
    source_note: str | None


@dataclass(frozen=True)
class RenderedExport:
    filename: str
    content_type: str
    markdown: str
    attachments: tuple[AttachmentRef, ...]


def _fail(code: str, message: str, http_status: int) -> None:
    raise ExportError(code, message, http_status)


def _as_mapping(value: object, field: str) -> Mapping:
    if not isinstance(value, Mapping):
        _fail(ERR_SNAPSHOT_INVALID, f"{field} phải là object.", HTTP_CONFLICT)
    return value


def _as_list(value: object, field: str) -> list:
    if not isinstance(value, list):
        _fail(ERR_SNAPSHOT_INVALID, f"{field} phải là list.", HTTP_CONFLICT)
    return value


def _positive_int(value: object, field: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        _fail(
            ERR_SNAPSHOT_INVALID,
            f"{field} phải là số nguyên dương.",
            HTTP_CONFLICT,
        )
    return value


def _required_text(
    value: object,
    field: str,
    *,
    max_length: int = MAX_TEXT_LENGTH,
    allow_empty: bool = False,
) -> str:
    if value is None and allow_empty:
        return ""
    if not isinstance(value, str):
        _fail(ERR_SNAPSHOT_INVALID, f"{field} phải là chuỗi.", HTTP_CONFLICT)
    text = value.strip()
    if not text and not allow_empty:
        _fail(ERR_SNAPSHOT_INVALID, f"{field} không được để trống.", HTTP_CONFLICT)
    if len(text) > max_length:
        _fail(
            ERR_SNAPSHOT_INVALID,
            f"{field} dài quá {max_length} ký tự.",
            HTTP_CONFLICT,
        )
    return text


def _display_name(value: object, field: str) -> str:
    """Nhận object ``{id, display_name}`` hoặc chuỗi tên."""

    if isinstance(value, str):
        return _required_text(value, field, max_length=200)
    if isinstance(value, Mapping):
        for key in ("display_name", "name", "full_name"):
            if isinstance(value.get(key), str) and value[key].strip():
                return value[key].strip()[:200]
    _fail(ERR_SNAPSHOT_INVALID, f"{field} thiếu tên hiển thị.", HTTP_CONFLICT)


def _escape_inline(text: str) -> str:
    """Chặn Markdown/HTML do nội dung case chèn vào câu văn."""

    collapsed = _HTML_TAG.sub(" ", text.replace("\r\n", "\n").replace("\r", "\n"))
    collapsed = " ".join(collapsed.split())
    return _INLINE_ESCAPE.sub(r"\\\1", collapsed)


def _escape_heading(text: str) -> str:
    return _INLINE_ESCAPE.sub(r"\\\1", " ".join(text.split()))


def _render_text_block(text: str) -> str:
    """Giữ xuống dòng nhưng vô hiệu hóa cú pháp Markdown ở đầu dòng."""

    cleaned = _HTML_TAG.sub(" ", text.replace("\r\n", "\n").replace("\r", "\n"))
    lines = []
    for line in cleaned.split("\n"):
        stripped = line.rstrip()
        if not stripped.strip():
            lines.append("")
            continue

        escaped = _INLINE_ESCAPE.sub(r"\\\1", stripped)
        escaped = _LINE_START.sub(r"\1\\\2\3", escaped)
        escaped = _NUMBERED_START.sub(r"\1\2\\\3\4", escaped)
        lines.append(escaped)
    return "\n".join(lines).strip()


def _safe_filename_part(value: str, fallback: str) -> str:
    part = _SAFE_FILENAME.sub("-", value.strip()).strip("-._")
    return part[:80] or fallback


def _attachment_url(prefix: str, attachment_id: int) -> str:
    return f"{prefix.rstrip('/')}/{attachment_id}"


def _validate_published(release: Mapping) -> None:
    status = release.get("status")
    if status != "published":
        _fail(
            ERR_NOT_PUBLISHED,
            "Chỉ release đã publish mới được export.",
            HTTP_CONFLICT,
        )
    _required_text(release.get("published_at"), "release.published_at")
    _positive_int(release.get("id"), "release.id")
    _required_text(release.get("version_label"), "release.version_label", max_length=40)


def _parse_attachments(
    raw_attachments: object,
    case_code: str,
) -> list[tuple[AttachmentRef, str | None]]:
    attachments = _as_list(raw_attachments, f"{case_code}.attachments")
    if not attachments:
        _fail(
            ERR_SNAPSHOT_SOURCE_MISSING,
            f"{case_code}: snapshot không có ảnh.",
            HTTP_CONFLICT,
        )
    if len(attachments) > MAX_ATTACHMENTS_PER_CASE:
        _fail(
            ERR_SNAPSHOT_INVALID,
            f"{case_code}: snapshot có hơn {MAX_ATTACHMENTS_PER_CASE} ảnh.",
            HTTP_CONFLICT,
        )

    parsed: list[tuple[AttachmentRef, str | None]] = []
    for index, raw in enumerate(attachments, start=1):
        attachment = _as_mapping(raw, f"{case_code}.attachments[{index}]")
        attachment_id = _positive_int(
            attachment.get("id"), f"{case_code}.attachments[{index}].id"
        )
        sha256 = attachment.get("sha256")
        if not isinstance(sha256, str) or not _SHA256.match(sha256.lower()):
            _fail(
                ERR_SNAPSHOT_SOURCE_MISSING,
                f"{case_code}: ảnh {attachment_id} thiếu SHA-256 hợp lệ.",
                HTTP_CONFLICT,
            )

        filename = attachment.get("filename") or attachment.get("original_filename")
        if not isinstance(filename, str) or not filename.strip():
            filename = f"attachment-{attachment_id}"
        filename = _safe_filename_part(filename, f"attachment-{attachment_id}")

        source_note = attachment.get("source_note")
        if source_note is not None and not isinstance(source_note, str):
            _fail(
                ERR_SNAPSHOT_INVALID,
                f"{case_code}: source_note của ảnh {attachment_id} phải là chuỗi.",
                HTTP_CONFLICT,
            )

        ref = AttachmentRef(
            id=attachment_id,
            sha256=sha256.lower(),
            filename=filename,
            source_note=source_note.strip() if source_note else None,
        )
        parsed.append((ref, ref.source_note))

    return parsed


def _case_cvat_line(raw_url: object, case_code: str, allowed_hosts) -> str:
    if raw_url is None or (isinstance(raw_url, str) and not raw_url.strip()):
        return "- **CVAT:** chưa có link."

    if not isinstance(raw_url, str):
        _fail(
            ERR_SNAPSHOT_INVALID,
            f"{case_code}: cvat_url phải là chuỗi hoặc null.",
            HTTP_CONFLICT,
        )

    info = parse_cvat_url(raw_url, allowed_hosts)
    if not info.ok:
        _fail(
            ERR_SNAPSHOT_INVALID,
            f"{case_code}: cvat_url trong snapshot không hợp lệ ({info.reason}).",
            HTTP_CONFLICT,
        )
    safe_url = quote(info.href, safe=":/?&=#%+._~-")
    return f"- **CVAT:** [{_escape_inline(info.label)}]({safe_url})"


def _render_item(
    item: Mapping,
    number: int,
    *,
    attachment_prefix: str,
    allowed_hosts,
) -> tuple[list[str], list[tuple[AttachmentRef, str | None]]]:
    snapshot = _as_mapping(item.get("snapshot"), "item.snapshot")
    schema_version = snapshot.get("schema_version")
    if schema_version != SCHEMA_VERSION:
        _fail(
            ERR_SNAPSHOT_INVALID,
            f"item {number}: schema_version phải là {SCHEMA_VERSION}.",
            HTTP_CONFLICT,
        )

    case = _as_mapping(snapshot.get("case"), "snapshot.case")
    decision = _as_mapping(snapshot.get("decision"), "snapshot.decision")

    case_code = _required_text(case.get("case_code"), "case.case_code", max_length=40)
    title = _required_text(case.get("title"), "case.title", max_length=200)
    question = _render_text_block(
        _required_text(case.get("question"), "case.question", max_length=10_000)
    )

    revision_no = _positive_int(decision.get("revision_no"), "decision.revision_no")
    decision_text = _render_text_block(
        _required_text(
            decision.get("decision_text"), "decision.decision_text"
        )
    )
    rationale = _render_text_block(
        _required_text(decision.get("rationale"), "decision.rationale")
    )
    guideline_ref = _required_text(
        decision.get("guideline_ref"), "decision.guideline_ref", max_length=500
    )
    approved_by = _display_name(decision.get("approved_by"), "decision.approved_by")
    approved_at = _required_text(decision.get("approved_at"), "decision.approved_at")
    revision_id = _positive_int(decision.get("id"), "decision.id")
    supersedes_id = decision.get("supersedes_revision_id")
    if supersedes_id is not None:
        _positive_int(supersedes_id, "decision.supersedes_revision_id")

    project_name = case.get("project_name") or case.get("project")
    if isinstance(project_name, Mapping):
        project_name = project_name.get("name")
    project_label = (
        _escape_inline(project_name.strip())
        if isinstance(project_name, str) and project_name.strip()
        else "—"
    )

    creator = case.get("creator")
    creator_label = (
        _escape_inline(_display_name(creator, "case.creator"))
        if creator is not None
        else "—"
    )

    tags = case.get("tags")
    if tags is None:
        tags_text = "—"
    else:
        tag_items = [
            f"`{_escape_inline(tag)}`"
            for tag in _as_list(tags, "case.tags")
            if isinstance(tag, str) and tag.strip()
        ]
        tags_text = ", ".join(tag_items) if tag_items else "—"

    refs = _parse_attachments(case.get("attachments"), case_code)

    lines = [
        f"## {number}. {_escape_heading(case_code)} — {_escape_heading(title)}",
        "",
        f"- **Revision:** r{revision_no} (id {revision_id})",
        f"- **Dự án:** {project_label}",
        f"- **Người tạo:** {creator_label}",
        f"- **Tags:** {tags_text}",
        _case_cvat_line(case.get("cvat_url"), case_code, allowed_hosts),
        "",
        "### Câu hỏi",
        "",
        question,
        "",
        "### Hình ảnh",
        "",
    ]

    for index, (ref, source_note) in enumerate(refs, start=1):
        url = _attachment_url(attachment_prefix, ref.id)
        lines.extend(
            [
                f"![{ref.filename}]({url})",
                "",
                f"- Ảnh {index}: id {ref.id} · SHA-256 `{ref.sha256}`",
            ]
        )
        if source_note:
            lines.append(f"- Nguồn: {_render_text_block(source_note)}")
        lines.append("")

    lines.extend(
        [
            "### Quyết định",
            "",
            decision_text,
            "",
            f"- **Lý do:** {rationale}",
            f"- **Quy tắc:** {_escape_inline(guideline_ref)}",
            f"- **Người duyệt:** {_escape_inline(approved_by)}",
            f"- **Ngày duyệt:** {_escape_inline(approved_at)}",
            f"- **ID revision trước:** {supersedes_id if supersedes_id is not None else '—'}",
            "",
            "---",
            "",
        ]
    )

    return lines, refs


def render_release_markdown(
    release: Mapping,
    *,
    attachment_url_prefix: str = "/api/attachments",
    allowed_cvat_hosts: Iterable[str] | str | None = None,
) -> RenderedExport:
    """Sinh Markdown từ ``ReleaseDetail`` snapshot.

    Args:
        release: ReleaseDetail dạng dict với ``status='published'``.
        attachment_url_prefix: Tiền tố URL ảnh; mặc định khớp API T09.

    Raises:
        ExportError: snapshot thiếu/sai, release chưa publish, hoặc thiếu ảnh.
    """

    release = _as_mapping(release, "release")
    _validate_published(release)

    release_id = release["id"]
    version_label = _required_text(
        release.get("version_label"), "release.version_label", max_length=40
    )
    project_id = release.get("project_id")
    if project_id is not None:
        _positive_int(project_id, "release.project_id")

    items = _as_list(release.get("items"), "release.items")
    if not items:
        _fail(
            ERR_SNAPSHOT_INVALID,
            "Release chưa có case nào để export.",
            HTTP_UNPROCESSABLE,
        )

    guideline_markdown = release.get("guideline_markdown")
    if guideline_markdown is not None and not isinstance(guideline_markdown, str):
        _fail(
            ERR_SNAPSHOT_INVALID,
            "release.guideline_markdown phải là chuỗi.",
            HTTP_CONFLICT,
        )
    guideline_markdown = (guideline_markdown or "").strip()
    if len(guideline_markdown) > MAX_GUIDELINE_LENGTH:
        _fail(
            ERR_SNAPSHOT_INVALID,
            "release.guideline_markdown quá dài.",
            HTTP_CONFLICT,
        )

    published_by = release.get("published_by")
    publisher_label = (
        _display_name(published_by, "release.published_by")
        if published_by is not None
        else "—"
    )
    published_at = _required_text(release.get("published_at"), "release.published_at")

    first_item = _as_mapping(items[0], "release.items[1]")
    first_case = _as_mapping(
        _as_mapping(first_item.get("snapshot"), "item.snapshot").get("case"),
        "snapshot.case",
    )
    project_name = first_case.get("project_name")
    if not isinstance(project_name, str) or not project_name.strip():
        project_name = f"Dự án {project_id}" if project_id else "Dự án"

    all_refs: list[AttachmentRef] = []
    body: list[str] = []
    for number, item in enumerate(items, start=1):
        rendered, refs = _render_item(
            _as_mapping(item, f"release.items[{number}]"),
            number,
            attachment_prefix=attachment_url_prefix,
            allowed_hosts=allowed_cvat_hosts,
        )
        body.extend(rendered)
        all_refs.extend(ref for ref, _ in refs)

    supersedes = release.get("supersedes_release_id")
    supersedes_text = (
        str(supersedes)
        if isinstance(supersedes, int) and not isinstance(supersedes, bool)
        else "—"
    )

    header = [
        f"# {_escape_heading(project_name)} — {_escape_heading(version_label)}",
        "",
        f"- **Release ID:** {release_id}",
        f"- **Dự án:** {_escape_inline(project_name)}",
        f"- **Phiên bản:** {_escape_inline(version_label)}",
        "- **Trạng thái:** published",
        f"- **Phát hành lúc:** {_escape_inline(published_at)}",
        f"- **Người phát hành:** {_escape_inline(publisher_label)}",
        f"- **Thay thế release:** {supersedes_text}",
        f"- **Số case:** {len(items)}",
        "",
        (
            "> Tài liệu sinh từ snapshot bất biến của release, không lấy nội dung "
            "case hiện tại. Ảnh dẫn qua API cần đăng nhập; file Markdown không dùng "
            "được offline nếu không có quyền xem ảnh."
        ),
        "",
        "## Mục lục",
        "",
    ]

    for number, item in enumerate(items, start=1):
        snapshot = _as_mapping(
            _as_mapping(item.get("snapshot"), "item.snapshot").get("case"),
            "snapshot.case",
        )
        case_code = str(snapshot.get("case_code") or f"case-{number}")
        title = str(snapshot.get("title") or "")
        header.append(
            f"{number}. {_escape_inline(case_code)} — {_escape_inline(title)}"
        )

    header.extend(["", "---", ""])

    if guideline_markdown:
        header.extend(
            [
                "## Hướng dẫn gốc của release",
                "",
                guideline_markdown,
                "",
                "---",
                "",
            ]
        )

    filename = (
        "guideline-"
        f"{_safe_filename_part(project_name, 'project')}-"
        f"{_safe_filename_part(version_label, 'version')}-"
        f"release-{release_id}.md"
    )

    markdown = "\n".join(header + body).rstrip() + "\n"

    unique_refs: list[AttachmentRef] = []
    seen_ids: dict[int, str] = {}
    for ref in all_refs:
        previous_hash = seen_ids.get(ref.id)
        if previous_hash is None:
            seen_ids[ref.id] = ref.sha256
            unique_refs.append(ref)
        elif previous_hash != ref.sha256:
            _fail(
                ERR_SNAPSHOT_INVALID,
                f"Ảnh id {ref.id} xuất hiện với hai hash khác nhau.",
                HTTP_CONFLICT,
            )

    return RenderedExport(
        filename=filename,
        content_type=CONTENT_TYPE_MARKDOWN,
        markdown=markdown,
        attachments=tuple(unique_refs),
    )


def verify_attachment_bytes(
    refs: Iterable[AttachmentRef],
    loader,
) -> None:
    """Kiểm bytes/hash trước khi trả file.

    ``loader(ref)`` phải trả bytes hoặc ``None`` nếu thiếu. Hàm không đọc file
    trực tiếp để route T09 tự quyết storage.
    """

    for ref in refs:
        data = loader(ref)
        if data is None:
            _fail(
                ERR_SNAPSHOT_SOURCE_MISSING,
                f"Thiếu bytes cho ảnh {ref.id}.",
                HTTP_CONFLICT,
            )
        digest = hashlib.sha256(data).hexdigest()
        if digest != ref.sha256:
            _fail(
                ERR_SNAPSHOT_SOURCE_MISSING,
                f"Hash ảnh {ref.id} không khớp snapshot.",
                HTTP_CONFLICT,
            )


__all__ = [
    "CONTENT_TYPE_MARKDOWN",
    "ERR_EXPORT_UNAVAILABLE",
    "ERR_NOT_PUBLISHED",
    "ERR_SNAPSHOT_INVALID",
    "ERR_SNAPSHOT_SOURCE_MISSING",
    "AttachmentRef",
    "ExportError",
    "RenderedExport",
    "render_release_markdown",
    "verify_attachment_bytes",
]
