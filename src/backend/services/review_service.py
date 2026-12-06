"""T10 - pure review workflow planner.

Module này chỉ chứa luật nghiệp vụ của luồng review, không import FastAPI,
SQLAlchemy hay đọc database. Route T10 sẽ:

1. Nạp case, số ảnh, revision mới nhất và actor từ session.
2. Gọi ``plan_review()``.
3. Ghi review_event (và decision_revision nếu approve), cập nhật case và
   audit trong **một transaction**.

Nhờ vậy state machine có thể test trước khi T09 cung cấp model/auth. Không
được dùng module này để thay kiểm tra quyền phía server: ``Actor`` phải được
lấy từ session đã xác thực, không lấy từ body/header do client gửi.
"""

from __future__ import annotations

from dataclasses import dataclass

STATUS_OPEN = "open"
STATUS_NEEDS_INFO = "needs_info"
STATUS_RESOLVED = "resolved"
STATUS_REJECTED = "rejected"

STATUSES = frozenset(
    {STATUS_OPEN, STATUS_NEEDS_INFO, STATUS_RESOLVED, STATUS_REJECTED}
)

ACTION_APPROVE = "approve"
ACTION_REQUEST_INFO = "request_info"
ACTION_REJECT = "reject"

ACTIONS = frozenset({ACTION_APPROVE, ACTION_REQUEST_INFO, ACTION_REJECT})

ROLE_REVIEWER = "reviewer"

MAX_REASON_LENGTH = 10_000
MAX_DECISION_TEXT_LENGTH = 20_000
MAX_GUIDELINE_REF_LENGTH = 500
MAX_CHANGE_REASON_LENGTH = 10_000

ERR_FORBIDDEN = "FORBIDDEN"
ERR_VERSION_CONFLICT = "VERSION_CONFLICT"
ERR_INVALID_STATE = "INVALID_STATE"
ERR_REVISION_CONFLICT = "REVISION_CONFLICT"
ERR_VALIDATION = "VALIDATION_ERROR"
ERR_NOT_READY = "NOT_READY"

HTTP_FORBIDDEN = 403
HTTP_CONFLICT = 409
HTTP_UNPROCESSABLE = 422


class ReviewError(Exception):
    """Lỗi nghiệp vụ có mã ổn định để route map sang HTTP response."""

    def __init__(self, code: str, message: str, http_status: int) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.http_status = http_status

    def as_dict(self) -> dict[str, str]:
        return {"code": self.code, "message": self.message}


@dataclass(frozen=True)
class Actor:
    """Người thực hiện, lấy từ session đã xác thực."""

    id: int
    role: str


@dataclass(frozen=True)
class CaseState:
    """Phần trạng thái case mà luồng review cần.

    ``has_real_cvat_link`` do route tính bằng validator CVAT phía server
    (cùng allowlist với T07). Placeholder hoặc URL sai phải là ``False``.
    """

    id: int
    status: str
    row_version: int
    created_by: int
    attachment_count: int
    has_real_cvat_link: bool = False


@dataclass(frozen=True)
class DecisionRevisionRef:
    """Revision mới nhất đã duyệt của case (nếu có)."""

    id: int
    revision_no: int


@dataclass(frozen=True)
class ReviewRequest:
    """Body POST /cases/{id}/reviews sau khi đã parse/validate kiểu cơ bản."""

    expected_version: int
    action: str
    reason: str
    decision_text: str | None = None
    guideline_ref: str | None = None
    supersedes_revision_id: int | None = None
    change_reason: str | None = None


@dataclass(frozen=True)
class ReviewEventDraft:
    case_id: int
    actor_id: int
    action: str
    reason: str
    from_status: str
    to_status: str


@dataclass(frozen=True)
class DecisionRevisionDraft:
    case_id: int
    revision_no: int
    decision_text: str
    rationale: str
    guideline_ref: str
    supersedes_revision_id: int | None


@dataclass(frozen=True)
class ReviewPlan:
    """Kết quả thuần để route ghi DB; chưa có ID/timestamp do server cấp."""

    case_id: int
    action: str
    from_status: str
    to_status: str
    next_row_version: int
    review_event: ReviewEventDraft
    decision_revision: DecisionRevisionDraft | None
    change_reason: str | None
    first_decision: bool

    @property
    def creates_revision(self) -> bool:
        return self.decision_revision is not None

    @property
    def sets_first_decided_at(self) -> bool:
        return self.first_decision


def plan_review(
    case: CaseState,
    actor: Actor,
    request: ReviewRequest,
    latest_revision: DecisionRevisionRef | None = None,
) -> ReviewPlan:
    """Kiểm tra và trả về kế hoạch ghi review.

    Raises:
        ReviewError: mã lỗi/HTTP status dùng trực tiếp ở route.
    """

    if actor.role != ROLE_REVIEWER:
        raise ReviewError(
            ERR_FORBIDDEN,
            "Chỉ reviewer được duyệt case.",
            HTTP_FORBIDDEN,
        )

    if actor.id == case.created_by:
        raise ReviewError(
            ERR_FORBIDDEN,
            "Reviewer không được duyệt case do chính mình tạo.",
            HTTP_FORBIDDEN,
        )

    _require_positive_int(request.expected_version, "expected_version")
    if request.expected_version != case.row_version:
        raise ReviewError(
            ERR_VERSION_CONFLICT,
            "Case đã thay đổi; hãy tải lại trước khi review.",
            HTTP_CONFLICT,
        )

    if case.status not in STATUSES:
        raise ReviewError(
            ERR_INVALID_STATE,
            "Trạng thái case không hợp lệ.",
            HTTP_CONFLICT,
        )

    if request.action not in ACTIONS:
        raise ReviewError(
            ERR_VALIDATION,
            "action phải là approve, request_info hoặc reject.",
            HTTP_UNPROCESSABLE,
        )

    reason = _required_text(request.reason, "reason", MAX_REASON_LENGTH)

    if request.action == ACTION_REQUEST_INFO:
        _ensure_no_decision_fields(request)
        if case.status != STATUS_OPEN:
            _raise_invalid_state(request.action, case.status)
        return _build_plan(
            case=case,
            actor=actor,
            request=request,
            reason=reason,
            to_status=STATUS_NEEDS_INFO,
            decision_revision=None,
            change_reason=None,
            first_decision=False,
        )

    if request.action == ACTION_REJECT:
        _ensure_no_decision_fields(request)
        if case.status not in (STATUS_OPEN, STATUS_NEEDS_INFO):
            _raise_invalid_state(request.action, case.status)
        return _build_plan(
            case=case,
            actor=actor,
            request=request,
            reason=reason,
            to_status=STATUS_REJECTED,
            decision_revision=None,
            change_reason=None,
            first_decision=False,
        )

    # approve
    decision_text = _required_text(
        request.decision_text, "decision_text", MAX_DECISION_TEXT_LENGTH
    )
    guideline_ref = _required_text(
        request.guideline_ref, "guideline_ref", MAX_GUIDELINE_REF_LENGTH
    )

    if case.status == STATUS_OPEN:
        if latest_revision is not None:
            raise ReviewError(
                ERR_INVALID_STATE,
                "Case đang open không được có decision revision.",
                HTTP_CONFLICT,
            )
        if request.supersedes_revision_id is not None:
            raise ReviewError(
                ERR_VALIDATION,
                "Approve lần đầu không được có supersedes_revision_id.",
                HTTP_UNPROCESSABLE,
            )
        if request.change_reason is not None:
            raise ReviewError(
                ERR_VALIDATION,
                "Approve lần đầu không được có change_reason.",
                HTTP_UNPROCESSABLE,
            )
        if case.attachment_count < 1:
            raise ReviewError(
                ERR_NOT_READY,
                "Case phải có ít nhất một ảnh trước khi duyệt.",
                HTTP_UNPROCESSABLE,
            )
        if not case.has_real_cvat_link:
            raise ReviewError(
                ERR_NOT_READY,
                "Case phải có link CVAT thật trước khi duyệt.",
                HTTP_UNPROCESSABLE,
            )

        decision_revision = DecisionRevisionDraft(
            case_id=case.id,
            revision_no=1,
            decision_text=decision_text,
            rationale=reason,
            guideline_ref=guideline_ref,
            supersedes_revision_id=None,
        )
        return _build_plan(
            case=case,
            actor=actor,
            request=request,
            reason=reason,
            to_status=STATUS_RESOLVED,
            decision_revision=decision_revision,
            change_reason=None,
            first_decision=True,
        )

    if case.status == STATUS_RESOLVED:
        if latest_revision is None:
            raise ReviewError(
                ERR_INVALID_STATE,
                "Case resolved nhưng không có decision revision.",
                HTTP_CONFLICT,
            )

        _require_positive_int(latest_revision.id, "latest_revision.id")
        _require_positive_int(latest_revision.revision_no, "latest_revision.revision_no")

        if request.supersedes_revision_id is None:
            raise ReviewError(
                ERR_REVISION_CONFLICT,
                "Cập nhật quyết định phải chỉ đúng revision mới nhất.",
                HTTP_CONFLICT,
            )
        _require_positive_int(
            request.supersedes_revision_id, "supersedes_revision_id"
        )
        if request.supersedes_revision_id != latest_revision.id:
            raise ReviewError(
                ERR_REVISION_CONFLICT,
                "supersedes_revision_id không phải revision mới nhất của case.",
                HTTP_CONFLICT,
            )

        change_reason = _required_text(
            request.change_reason, "change_reason", MAX_CHANGE_REASON_LENGTH
        )
        decision_revision = DecisionRevisionDraft(
            case_id=case.id,
            revision_no=latest_revision.revision_no + 1,
            decision_text=decision_text,
            rationale=reason,
            guideline_ref=guideline_ref,
            supersedes_revision_id=latest_revision.id,
        )
        return _build_plan(
            case=case,
            actor=actor,
            request=request,
            reason=reason,
            to_status=STATUS_RESOLVED,
            decision_revision=decision_revision,
            change_reason=change_reason,
            first_decision=False,
        )

    _raise_invalid_state(request.action, case.status)


def _build_plan(
    *,
    case: CaseState,
    actor: Actor,
    request: ReviewRequest,
    reason: str,
    to_status: str,
    decision_revision: DecisionRevisionDraft | None,
    change_reason: str | None,
    first_decision: bool,
) -> ReviewPlan:
    return ReviewPlan(
        case_id=case.id,
        action=request.action,
        from_status=case.status,
        to_status=to_status,
        next_row_version=case.row_version + 1,
        review_event=ReviewEventDraft(
            case_id=case.id,
            actor_id=actor.id,
            action=request.action,
            reason=reason,
            from_status=case.status,
            to_status=to_status,
        ),
        decision_revision=decision_revision,
        change_reason=change_reason,
        first_decision=first_decision,
    )


def _ensure_no_decision_fields(request: ReviewRequest) -> None:
    fields = (
        "decision_text",
        "guideline_ref",
        "supersedes_revision_id",
        "change_reason",
    )
    for field in fields:
        if getattr(request, field) is not None:
            raise ReviewError(
                ERR_VALIDATION,
                f"{field} phải vắng hoặc null với action {request.action}.",
                HTTP_UNPROCESSABLE,
            )


def _required_text(value: object, field: str, max_length: int) -> str:
    if not isinstance(value, str):
        raise ReviewError(
            ERR_VALIDATION,
            f"{field} phải là chuỗi.",
            HTTP_UNPROCESSABLE,
        )

    text = value.strip()
    if not text:
        raise ReviewError(
            ERR_VALIDATION,
            f"{field} không được để trống.",
            HTTP_UNPROCESSABLE,
        )
    if len(text) > max_length:
        raise ReviewError(
            ERR_VALIDATION,
            f"{field} dài quá {max_length} ký tự.",
            HTTP_UNPROCESSABLE,
        )
    return text


def _require_positive_int(value: object, field: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ReviewError(
            ERR_VALIDATION,
            f"{field} phải là số nguyên dương.",
            HTTP_UNPROCESSABLE,
        )
    return value


def _raise_invalid_state(action: str, status: str) -> None:
    raise ReviewError(
        ERR_INVALID_STATE,
        f"Không thể {action} case ở trạng thái {status}.",
        HTTP_CONFLICT,
    )


__all__ = [
    "ACTIONS",
    "ACTION_APPROVE",
    "ACTION_REJECT",
    "ACTION_REQUEST_INFO",
    "Actor",
    "CaseState",
    "DecisionRevisionDraft",
    "DecisionRevisionRef",
    "ERR_FORBIDDEN",
    "ERR_INVALID_STATE",
    "ERR_NOT_READY",
    "ERR_REVISION_CONFLICT",
    "ERR_VALIDATION",
    "ERR_VERSION_CONFLICT",
    "ReviewError",
    "ReviewEventDraft",
    "ReviewPlan",
    "ReviewRequest",
    "ROLE_REVIEWER",
    "STATUSES",
    "STATUS_NEEDS_INFO",
    "STATUS_OPEN",
    "STATUS_REJECTED",
    "STATUS_RESOLVED",
    "plan_review",
]
