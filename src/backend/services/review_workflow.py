"""T10 transaction orchestration. Adapter T09 must implement the repository protocol."""

from contextlib import AbstractContextManager
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Mapping, Protocol

from .review_service import (
    Actor, CaseState, DecisionRevisionRef, ReviewError, ReviewPlan,
    ReviewRequest, ERR_VERSION_CONFLICT, plan_review,
)


class ReviewRepository(Protocol):
    """All methods run within transaction(); exceptions must roll back all writes.

    Load case, revisions and attachments in a consistent transaction. Every
    case mutation and attachment change must increment row_version. The CAS
    update serializes competing reviews; the database must also enforce unique
    (case_id, revision_no) and immutable revisions.
    """

    def transaction(self) -> AbstractContextManager: ...
    def load_case(self, case_id: int) -> CaseState | None: ...
    def latest_revision(self, case_id: int) -> DecisionRevisionRef | None: ...
    def compare_and_update_case(
        self, case_id: int, expected_version: int, plan: ReviewPlan, at: datetime
    ) -> bool: ...
    def insert_event(self, plan: ReviewPlan, at: datetime) -> Mapping[str, Any]: ...
    def insert_revision(
        self, plan: ReviewPlan, event: Mapping[str, Any], at: datetime
    ) -> Mapping[str, Any]: ...
    def insert_audit(self, plan: ReviewPlan, event: Mapping[str, Any], at: datetime) -> None: ...
    def resubmit_ready(self, case_id: int) -> bool:
        """Validate current question and image(s) within the transaction."""
        ...
    def compare_and_resubmit(self, case_id: int, expected_version: int,
                             at: datetime) -> bool: ...
    def insert_resubmit_audit(self, case_id: int, actor_id: int, at: datetime) -> None: ...
    def case_detail(self, case_id: int, actor: Actor) -> Mapping[str, Any]:
        """Return API CaseDetail filtered for the authenticated actor."""
        ...
    def history(self, case_id: int, page: int, page_size: int) -> tuple[list, int]:
        """Return public history DTOs in created_at DESC, id DESC order."""
        ...


class ReviewCaseNotFound(Exception):
    pass


@dataclass(frozen=True)
class ReviewResult:
    case_id: int
    case_status: str
    row_version: int
    review: Mapping[str, Any]
    decision_revision: Mapping[str, Any] | None


def execute_review(
    repository: ReviewRepository, case_id: int, actor: Actor,
    request: ReviewRequest, *, now: datetime,
) -> ReviewResult:
    """Perform a review atomically; actor must come from an authenticated session."""
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("now must be timezone-aware")
    with repository.transaction():
        case = repository.load_case(case_id)
        if case is None:
            raise ReviewCaseNotFound(case_id)
        latest = repository.latest_revision(case_id)
        plan = plan_review(case, actor, request, latest)
        if not repository.compare_and_update_case(case_id, request.expected_version, plan, now):
            raise ReviewError(
                ERR_VERSION_CONFLICT, "Case đã thay đổi; hãy tải lại trước khi review.", 409
            )
        event = repository.insert_event(plan, now)
        revision = (
            repository.insert_revision(plan, event, now) if plan.creates_revision else None
        )
        repository.insert_audit(plan, event, now)
        return ReviewResult(case_id, plan.to_status, plan.next_row_version, event, revision)


def resubmit_case(repository: ReviewRepository, case_id: int, actor: Actor,
                  expected_version: int, *, now: datetime) -> Mapping[str, Any]:
    """Owner resubmits a needs_info case in one transaction."""
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("now must be timezone-aware")
    with repository.transaction():
        case = repository.load_case(case_id)
        if case is None:
            raise ReviewCaseNotFound(case_id)
        if actor.id != case.created_by:
            raise ReviewError("FORBIDDEN", "Chỉ chủ case được gửi lại.", 403)
        if isinstance(expected_version, bool) or not isinstance(expected_version, int) or expected_version < 1:
            raise ReviewError("VALIDATION_ERROR", "expected_version phải là số nguyên dương.", 422)
        if expected_version != case.row_version:
            raise ReviewError("VERSION_CONFLICT", "Case đã thay đổi; hãy tải lại.", 409)
        if case.status != "needs_info":
            raise ReviewError("INVALID_STATE", "Case không ở trạng thái needs_info.", 409)
        if not repository.resubmit_ready(case_id):
            raise ReviewError("NOT_READY", "Case cần câu hỏi và ảnh hợp lệ.", 422)
        if not repository.compare_and_resubmit(case_id, expected_version, now):
            raise ReviewError("VERSION_CONFLICT", "Case đã thay đổi; hãy tải lại.", 409)
        repository.insert_resubmit_audit(case_id, actor.id, now)
        return repository.case_detail(case_id, actor)


def get_review_history(repository: ReviewRepository, case_id: int, *,
                       page: int, page_size: int) -> dict:
    """Return repository-projected public history; never return reference notes."""
    if page < 1 or not 1 <= page_size <= 100:
        raise ReviewError("VALIDATION_ERROR", "Phân trang không hợp lệ.", 422)
    if repository.load_case(case_id) is None:
        raise ReviewCaseNotFound(case_id)
    items, total = repository.history(case_id, page, page_size)
    return {"items": items, "page": page, "page_size": page_size, "total": total}
