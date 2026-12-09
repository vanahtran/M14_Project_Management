"""Concrete T10 repository over the T09/T17 SQLAlchemy models.

Every write used by ``review_workflow.execute_review``/``resubmit_case`` runs
inside one transaction. The conditional ``row_version`` update is the first
write of a review, so two concurrent reviewers cannot both create a revision.
"""

from __future__ import annotations

import hashlib
from collections.abc import Mapping
from contextlib import contextmanager
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..db import advance_case_version, transaction
from ..errors import ApiError
from ..models import (
    ActivityLog,
    Attachment,
    DecisionRevision,
    EdgeCase,
    Project,
    ReviewEvent,
    User,
)
from .case_service import build_case_snapshot, case_dto
from .cvat_url import parse_cvat_url
from .image_service import attachment_path
from .release_service import publication_status
from .review_service import (
    Actor,
    CaseState,
    DecisionRevisionRef,
    ReviewError,
    ReviewPlan,
)

_AUDIT_ACTIONS = {
    "approve": "review_approved",
    "request_info": "review_info_requested",
    "reject": "review_rejected",
}


def _timestamp(value: datetime) -> str:
    return (
        value.astimezone(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")
    )


class SQLiteReviewRepository:
    """Adapter for one request-scoped session; never commits outside methods."""

    def __init__(self, db: Session, settings):
        self.db = db
        self.settings = settings

    @contextmanager
    def transaction(self):
        with transaction(self.db):
            yield

    def load_case(self, case_id: int) -> CaseState | None:
        case = self.db.get(EdgeCase, case_id)
        if case is None:
            return None
        attachment_count = (
            self.db.scalar(
                select(func.count())
                .select_from(Attachment)
                .where(Attachment.case_id == case_id)
            )
            or 0
        )
        cvat = parse_cvat_url(case.cvat_url, self.settings.cvat_allowed_hosts)
        return CaseState(
            id=case.id,
            status=case.status,
            row_version=case.row_version,
            created_by=case.created_by,
            attachment_count=attachment_count,
            has_real_cvat_link=cvat.ok,
        )

    def latest_revision(self, case_id: int) -> DecisionRevisionRef | None:
        row = self.db.scalar(
            select(DecisionRevision)
            .where(DecisionRevision.case_id == case_id)
            .order_by(DecisionRevision.revision_no.desc())
            .limit(1)
        )
        return (
            DecisionRevisionRef(id=row.id, revision_no=row.revision_no)
            if row is not None
            else None
        )

    def compare_and_update_case(
        self,
        case_id: int,
        expected_version: int,
        plan: ReviewPlan,
        at: datetime,
    ) -> bool:
        values: dict[str, Any] = {"status": plan.to_status}
        if plan.sets_first_decided_at:
            values["first_decided_at"] = _timestamp(at)
        advanced = advance_case_version(self.db, case_id, expected_version, **values)
        if advanced and plan.creates_revision:
            self._require_source_images(case_id)
        return advanced

    def _require_source_images(self, case_id: int) -> None:
        """Check sources after the CAS obtains the writer lock, before commit.

        Failure rolls back the case version/status/timestamp as well. Inspect
        every attachment, since the approved snapshot will contain all of them.
        """
        images = self.db.scalars(
            select(Attachment).where(Attachment.case_id == case_id)
        ).all()
        try:
            if not images:
                raise ValueError("No source images")
            for image in images:
                path = attachment_path(self.settings.upload_dir, image.storage_key)
                with path.open("rb") as source:
                    # Metadata limits size to 5 MiB. Do not read an arbitrarily
                    # large corrupted/replaced file fully into memory.
                    data = source.read(image.size_bytes + 1)
                if (
                    len(data) != image.size_bytes
                    or hashlib.sha256(data).hexdigest() != image.sha256
                ):
                    raise ValueError("Source image differs from stored metadata")
        except (OSError, ValueError, ApiError):
            raise ReviewError(
                "NOT_READY",
                "Ảnh case bị thiếu hoặc sai hash; cần khôi phục nguồn ảnh trước khi gửi lại hoặc duyệt.",
                422,
            ) from None

    def insert_event(self, plan: ReviewPlan, at: datetime) -> Mapping[str, Any]:
        draft = plan.review_event
        event = ReviewEvent(
            case_id=draft.case_id,
            actor_id=draft.actor_id,
            action=draft.action,
            reason=draft.reason,
            from_status=draft.from_status,
            to_status=draft.to_status,
            created_at=_timestamp(at),
        )
        self.db.add(event)
        self.db.flush()
        actor = self.db.get(User, draft.actor_id)
        if actor is None:
            raise RuntimeError("Review actor no longer exists.")
        return {
            "id": event.id,
            "action": event.action,
            "reason": event.reason,
            "actor": {"id": actor.id, "display_name": actor.display_name},
            "created_at": event.created_at,
        }

    def insert_revision(
        self, plan: ReviewPlan, event: Mapping[str, Any], at: datetime
    ) -> Mapping[str, Any]:
        draft = plan.decision_revision
        case = self.db.get(EdgeCase, plan.case_id)
        approver = self.db.get(User, plan.review_event.actor_id)
        if draft is None or case is None or approver is None:
            raise RuntimeError("Review plan cannot be persisted.")
        # advance_case_version updates through SQL, so refresh the ORM object
        # before capturing status/updated_at in the immutable snapshot.
        self.db.refresh(case)
        revision = DecisionRevision(
            case_id=draft.case_id,
            review_event_id=event["id"],
            revision_no=draft.revision_no,
            decision_text=draft.decision_text,
            rationale=draft.rationale,
            guideline_ref=draft.guideline_ref,
            approved_by=approver.id,
            approved_at=_timestamp(at),
            supersedes_revision_id=draft.supersedes_revision_id,
            case_snapshot=build_case_snapshot(self.db, case, approver),
        )
        self.db.add(revision)
        self.db.flush()
        project = self.db.get(Project, case.project_id)
        return {
            "id": revision.id,
            "case_id": revision.case_id,
            "revision_no": revision.revision_no,
            "decision_text": revision.decision_text,
            "rationale": revision.rationale,
            "guideline_ref": revision.guideline_ref,
            "approved_by": {
                "id": approver.id,
                "display_name": approver.display_name,
            },
            "approved_at": revision.approved_at,
            "supersedes_revision_id": revision.supersedes_revision_id,
            "publication_status": publication_status(
                self.db, revision.id, project.current_release_id if project else None
            ),
        }

    def insert_audit(
        self, plan: ReviewPlan, event: Mapping[str, Any], at: datetime
    ) -> None:
        payload = {
            "review_event_id": event["id"],
            "from_status": plan.from_status,
            "to_status": plan.to_status,
            "row_version": plan.next_row_version,
        }
        if plan.change_reason is not None:
            payload["change_reason"] = plan.change_reason
        self.db.add(
            ActivityLog(
                actor_id=plan.review_event.actor_id,
                entity_type="edge_case",
                entity_id=plan.case_id,
                action=_AUDIT_ACTIONS[plan.action],
                payload=payload,
                created_at=_timestamp(at),
            )
        )

    def resubmit_ready(self, case_id: int) -> bool:
        case = self.db.get(EdgeCase, case_id)
        if case is None or not case.question.strip():
            return False
        return bool(
            self.db.scalar(
                select(func.count())
                .select_from(Attachment)
                .where(Attachment.case_id == case_id)
            )
        )

    def compare_and_resubmit(
        self, case_id: int, expected_version: int, at: datetime
    ) -> bool:
        advanced = advance_case_version(
            self.db, case_id, expected_version, status="open"
        )
        if advanced:
            self._require_source_images(case_id)
        return advanced

    def insert_resubmit_audit(self, case_id: int, actor_id: int, at: datetime) -> None:
        self.db.add(
            ActivityLog(
                actor_id=actor_id,
                entity_type="edge_case",
                entity_id=case_id,
                action="case_resubmitted",
                payload={"to_status": "open"},
                created_at=_timestamp(at),
            )
        )

    def case_detail(self, case_id: int, actor: Actor) -> Mapping[str, Any]:
        case = self.db.get(EdgeCase, case_id)
        user = self.db.get(User, actor.id)
        if case is None or user is None:
            raise RuntimeError("Case or actor no longer exists.")
        self.db.refresh(case)
        return case_dto(self.db, case, user, reviews_enabled=True)

    def history(
        self, case_id: int, page: int, page_size: int
    ) -> tuple[list[dict], int]:
        total = (
            self.db.scalar(
                select(func.count())
                .select_from(ReviewEvent)
                .where(ReviewEvent.case_id == case_id)
            )
            or 0
        )
        events = self.db.scalars(
            select(ReviewEvent)
            .where(ReviewEvent.case_id == case_id)
            .order_by(ReviewEvent.created_at.desc(), ReviewEvent.id.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        ).all()
        case = self.db.get(EdgeCase, case_id)
        project = self.db.get(Project, case.project_id) if case is not None else None
        current_release_id = project.current_release_id if project else None
        items = []
        for event in events:
            actor = self.db.get(User, event.actor_id)
            revision = self.db.scalar(
                select(DecisionRevision).where(
                    DecisionRevision.review_event_id == event.id
                )
            )
            decision = None
            if revision is not None:
                approver = self.db.get(User, revision.approved_by)
                decision = {
                    "id": revision.id,
                    "case_id": revision.case_id,
                    "revision_no": revision.revision_no,
                    "decision_text": revision.decision_text,
                    "rationale": revision.rationale,
                    "guideline_ref": revision.guideline_ref,
                    "approved_by": {
                        "id": approver.id,
                        "display_name": approver.display_name,
                    },
                    "approved_at": revision.approved_at,
                    "supersedes_revision_id": revision.supersedes_revision_id,
                    "publication_status": publication_status(
                        self.db, revision.id, current_release_id
                    ),
                }
            items.append(
                {
                    "review": {
                        "id": event.id,
                        "action": event.action,
                        "reason": event.reason,
                        "actor": {
                            "id": actor.id,
                            "display_name": actor.display_name,
                        },
                        "created_at": event.created_at,
                    },
                    "decision_revision": decision,
                }
            )
        return items, total
