"""Service logic for T20 reuse events, impacted tasks, and metrics."""

from __future__ import annotations

from collections.abc import Iterable
from datetime import UTC, datetime
from statistics import mean, median

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..db import transaction
from ..errors import ApiError
from ..models import (
    ActivityLog,
    AnswerAttempt,
    DecisionRevision,
    EdgeCase,
    GuidelineRelease,
    Project,
    ReleaseItem,
    ReuseEvent,
    User,
    utc_now,
)
from ..reuse_schemas import ReuseEventCreateBody
from .cvat_url import parse_cvat_url


def _parse_iso_utc(raw: str, field_name: str) -> datetime:
    text = raw.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
    except ValueError as exc:
        raise ApiError(
            422,
            "VALIDATION_ERROR",
            f"Tham số {field_name} phải là timestamp ISO 8601 UTC hợp lệ.",
            [{"field": field_name, "message": "Invalid ISO 8601 timestamp"}],
        ) from exc
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=UTC)
    return dt.astimezone(UTC)


def _format_utc(dt: datetime) -> str:
    return (
        dt.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%S.")
        + f"{dt.microsecond // 1000:03d}Z"
    )


def _serialize_reuse_event(event: ReuseEvent, *, deduplicated: bool) -> dict:
    return {
        "id": event.id,
        "user_id": event.user_id,
        "release_item_id": event.release_item_id,
        "revision_id": event.revision_id,
        "target_task_key": event.target_task_key,
        "target_cvat_url": event.target_cvat_url,
        "scene_key": event.scene_key,
        "application_note": event.application_note,
        "attempt_id": event.attempt_id,
        "data_kind": event.data_kind,
        "created_at": event.created_at,
        "deduplicated": deduplicated,
    }


def _find_existing(db: Session, user_id: int, body: ReuseEventCreateBody):
    return db.scalar(
        select(ReuseEvent).where(
            ReuseEvent.user_id == user_id,
            ReuseEvent.target_task_key == body.target_task_key,
            ReuseEvent.revision_id == body.revision_id,
        )
    )


def _deduplicate(existing: ReuseEvent, body: ReuseEventCreateBody) -> tuple[dict, bool]:
    if (
        existing.release_item_id != body.release_item_id
        or existing.scene_key != body.scene_key
        or existing.application_note != body.application_note
        or existing.target_cvat_url != body.target_cvat_url
        or existing.attempt_id != body.attempt_id
    ):
        raise ApiError(
            409, "DUPLICATE_CONFLICT", "Sự kiện reuse đã tồn tại với metadata khác."
        )
    return _serialize_reuse_event(existing, deduplicated=True), False


def record_reuse_event(
    db: Session,
    *,
    user: User,
    body: ReuseEventCreateBody,
    allowed_cvat_hosts: Iterable[str] | str | None = None,
) -> tuple[dict, bool]:
    """Record a reuse event with idempotency and current-release enforcement.

    Checks for an existing event by (user_id, target_task_key, revision_id) BEFORE
    checking whether the release is still current, so retries of valid past events
    succeed with deduplicated=True even after a newer release is published.
    """
    user_id = user.id
    existing = _find_existing(db, user_id, body)
    if existing is not None:
        return _deduplicate(existing, body)

    release_item = db.get(ReleaseItem, body.release_item_id)
    if release_item is None:
        raise ApiError(404, "NOT_FOUND", "Không tìm thấy release item.")
    if release_item.revision_id != body.revision_id:
        raise ApiError(
            422,
            "VALIDATION_ERROR",
            "revision_id không khớp với release_item_id.",
            [{"field": "revision_id", "message": "Mismatch with release_item_id"}],
        )

    release = db.get(GuidelineRelease, release_item.release_id)
    project = db.get(Project, release_item.project_id)
    if release is None or project is None:
        raise ApiError(404, "NOT_FOUND", "Không tìm thấy release hoặc project.")
    if release.status != "published" or project.current_release_id != release.id:
        # A winner may have committed after our first lookup, then a publisher
        # moved the pointer. Preserve retry semantics before rejecting old releases.
        existing = _find_existing(db, user_id, body)
        if existing is not None:
            return _deduplicate(existing, body)
        raise ApiError(
            409,
            "RELEASE_NOT_CURRENT",
            "Chỉ được ghi reuse trên phiên bản guideline hiện hành đã phát hành.",
        )

    edge_case = db.get(EdgeCase, release_item.case_id)
    if edge_case is None:
        raise ApiError(404, "NOT_FOUND", "Không tìm thấy case nguồn.")
    if body.scene_key == edge_case.source_scene_key:
        raise ApiError(
            422,
            "VALIDATION_ERROR",
            "scene_key đích phải khác scene_key của case nguồn.",
            [{"field": "scene_key", "message": "Must differ from source_scene_key"}],
        )

    if body.target_cvat_url is not None:
        parsed = parse_cvat_url(body.target_cvat_url, allowed_hosts=allowed_cvat_hosts)
        if not parsed.ok:
            raise ApiError(
                422,
                "VALIDATION_ERROR",
                parsed.message,
                [{"field": "target_cvat_url", "message": parsed.message}],
            )

    if body.attempt_id is not None:
        attempt = db.get(AnswerAttempt, body.attempt_id)
        if attempt is None:
            raise ApiError(404, "NOT_FOUND", "Không tìm thấy answer attempt.")
        if (
            attempt.project_id != release_item.project_id
            or attempt.phase != "pilot"
            or attempt.method != "app"
            or attempt.data_kind != "pilot"
            or attempt.scene_key != body.scene_key
            or not user.participant_code
            or not user.participant_code.strip()
            or attempt.participant_code != user.participant_code
        ):
            raise ApiError(
                422,
                "VALIDATION_ERROR",
                "attempt_id không hợp lệ cho lượt pilot của người dùng hiện tại.",
                [{"field": "attempt_id", "message": "Invalid pilot attempt"}],
            )
        data_kind = "pilot"
    else:
        if edge_case.data_kind == "pilot":
            raise ApiError(
                422,
                "VALIDATION_ERROR",
                "Case loại pilot bắt buộc phải liên kết attempt_id.",
                [{"field": "attempt_id", "message": "Required for pilot source case"}],
            )
        data_kind = edge_case.data_kind

    event = ReuseEvent(
        user_id=user_id,
        release_item_id=release_item.id,
        revision_id=body.revision_id,
        attempt_id=body.attempt_id,
        target_task_key=body.target_task_key,
        target_cvat_url=body.target_cvat_url,
        scene_key=body.scene_key,
        application_note=body.application_note,
        data_kind=data_kind,
        created_at=utc_now(),
    )
    try:
        with transaction(db):
            db.add(event)
            db.flush()
            # The insert obtains SQLite's writer lock. Recheck the pointer now,
            # so a publication between validation and insert cannot be missed.
            db.refresh(project)
            if project.current_release_id != release.id:
                raise ApiError(
                    409, "RELEASE_NOT_CURRENT", "Guideline hiện hành đã thay đổi."
                )
            db.add(
                ActivityLog(
                    actor_id=user_id,
                    entity_type="reuse_event",
                    entity_id=event.id,
                    action="reuse_recorded",
                    payload={
                        "revision_id": body.revision_id,
                        "release_item_id": body.release_item_id,
                        "target_task_key": body.target_task_key,
                        "data_kind": data_kind,
                    },
                )
            )
    except IntegrityError:
        # Another request may have inserted the UNIQUE key after our lookup.
        # transaction() rolled back; compare the committed winner's metadata.
        existing = _find_existing(db, user_id, body)
        if existing is None:
            raise
        return _deduplicate(existing, body)
    db.refresh(event)
    return _serialize_reuse_event(event, deduplicated=False), True


def list_impacted_tasks(
    db: Session,
    *,
    revision_id: int,
    page: int = 1,
    page_size: int = 20,
) -> dict:
    revision = db.get(DecisionRevision, revision_id)
    if revision is None:
        raise ApiError(404, "NOT_FOUND", "Không tìm thấy decision revision.")

    rows = db.execute(
        select(ReuseEvent, User)
        .join(User, ReuseEvent.user_id == User.id)
        .where(ReuseEvent.revision_id == revision_id)
        .order_by(ReuseEvent.target_task_key.asc(), ReuseEvent.created_at.asc())
    ).all()

    grouped: dict[str, dict] = {}
    for event, actor in rows:
        entry = grouped.get(event.target_task_key)
        if entry is None:
            entry = {
                "target_task_key": event.target_task_key,
                "users_map": {},
                "first_used_at": event.created_at,
                "last_used_at": event.created_at,
                "scene_keys": [],
                "scene_set": set(),
            }
            grouped[event.target_task_key] = entry
        entry["users_map"][actor.id] = {
            "id": actor.id,
            "display_name": actor.display_name,
        }
        entry["first_used_at"] = min(entry["first_used_at"], event.created_at)
        entry["last_used_at"] = max(entry["last_used_at"], event.created_at)
        if event.scene_key not in entry["scene_set"]:
            entry["scene_set"].add(event.scene_key)
            entry["scene_keys"].append(event.scene_key)

    all_items = [
        {
            "target_task_key": item["target_task_key"],
            "users": sorted(item["users_map"].values(), key=lambda u: u["id"]),
            "first_used_at": item["first_used_at"],
            "last_used_at": item["last_used_at"],
            "scene_keys": item["scene_keys"],
        }
        for item in grouped.values()
    ]
    total = len(all_items)
    start = (page - 1) * page_size
    return {
        "items": all_items[start : start + page_size],
        "page": page,
        "page_size": page_size,
        "total": total,
    }


def _summarize_attempts(attempts: list[AnswerAttempt]) -> dict:
    n_total = len(attempts)
    completed = [a for a in attempts if a.outcome == "completed"]
    n_completed = len(completed)
    valid = [a for a in attempts if a.is_valid]
    n_valid = len(valid)
    timed = [
        a
        for a in attempts
        if a.is_valid and a.outcome == "completed" and a.elapsed_seconds is not None
    ]
    n_timed = len(timed)
    graded = [a for a in timed if a.is_correct is not None]
    n_graded = len(graded)
    n_correct = sum(1 for a in graded if a.is_correct)
    n_timed_out = sum(1 for a in attempts if a.outcome == "timed_out")
    n_abandoned = sum(1 for a in attempts if a.outcome == "abandoned")

    durations = [a.elapsed_seconds for a in timed if a.elapsed_seconds is not None]
    mean_sec = round(mean(durations), 2) if durations else None
    median_sec = round(median(durations), 2) if durations else None
    accuracy = round(n_correct / n_graded, 4) if n_graded else None

    return {
        "n_total": n_total,
        "n_completed": n_completed,
        "n_valid": n_valid,
        "n_timed": n_timed,
        "n_graded": n_graded,
        "n_correct": n_correct,
        "n_timed_out": n_timed_out,
        "n_abandoned": n_abandoned,
        "mean_seconds": mean_sec,
        "median_seconds": median_sec,
        "accuracy": accuracy,
    }


def compute_metrics(
    db: Session,
    *,
    project_id: int,
    from_raw: str,
    to_raw: str,
    data_kind: str,
    protocol_version: str | None = None,
) -> dict:
    project = db.get(Project, project_id)
    if project is None:
        raise ApiError(404, "NOT_FOUND", "Không tìm thấy project.")

    from_dt = _parse_iso_utc(from_raw, "from")
    to_dt = _parse_iso_utc(to_raw, "to")
    if from_dt >= to_dt:
        raise ApiError(
            422,
            "VALIDATION_ERROR",
            "Khoảng thời gian phải thỏa mãn from < to.",
            [{"field": "from", "message": "from must be earlier than to"}],
        )

    if data_kind not in {"operational", "pilot", "demo"}:
        raise ApiError(
            422,
            "VALIDATION_ERROR",
            "data_kind phải là operational, pilot hoặc demo.",
            [{"field": "data_kind", "message": "Invalid data_kind"}],
        )

    if data_kind == "pilot" and (not protocol_version or not protocol_version.strip()):
        raise ApiError(
            422,
            "VALIDATION_ERROR",
            "data_kind=pilot bắt buộc truyền protocol_version.",
            [{"field": "protocol_version", "message": "Required for pilot"}],
        )

    proto = protocol_version.strip() if protocol_version else None
    generated_at = datetime.now(UTC)

    if data_kind in {"operational", "demo"}:
        cases = db.scalars(
            select(EdgeCase).where(
                EdgeCase.project_id == project_id,
                EdgeCase.data_kind == data_kind,
            )
        ).all()
        cohort_cases = [
            c
            for c in cases
            if from_dt <= _parse_iso_utc(c.created_at, "created_at") < to_dt
        ]
        decision_latencies = []
        answer_latencies = []
        pending_count = 0
        for c in cohort_cases:
            c_dt = _parse_iso_utc(c.created_at, "created_at")
            if c.first_decided_at:
                d_dt = _parse_iso_utc(c.first_decided_at, "first_decided_at")
                decision_latencies.append((d_dt - c_dt).total_seconds())
            if c.first_usable_at:
                u_dt = _parse_iso_utc(c.first_usable_at, "first_usable_at")
                answer_latencies.append((u_dt - c_dt).total_seconds())
            elif c.status != "rejected":
                pending_count += 1

        operational = {
            "case_count": len(cohort_cases),
            "pending_count": pending_count,
            "first_decision_count": len(decision_latencies),
            "usable_count": len(answer_latencies),
            "mean_decision_seconds": (
                round(mean(decision_latencies), 2) if decision_latencies else None
            ),
            "median_decision_seconds": (
                round(median(decision_latencies), 2) if decision_latencies else None
            ),
            "mean_answer_seconds": (
                round(mean(answer_latencies), 2) if answer_latencies else None
            ),
            "median_answer_seconds": (
                round(median(answer_latencies), 2) if answer_latencies else None
            ),
        }

        reuse_rows = db.execute(
            select(ReuseEvent, ReleaseItem.case_id)
            .join(ReleaseItem, ReuseEvent.release_item_id == ReleaseItem.id)
            .where(
                ReleaseItem.project_id == project_id,
                ReuseEvent.data_kind == data_kind,
            )
        ).all()
        cohort_reuses = [
            (ev, cid)
            for ev, cid in reuse_rows
            if from_dt <= _parse_iso_utc(ev.created_at, "created_at") < to_dt
        ]
        return {
            "project_id": project_id,
            "from": _format_utc(from_dt),
            "to": _format_utc(to_dt),
            "data_kind": data_kind,
            "protocol_version": None,
            "generated_at": _format_utc(generated_at),
            "operational": operational,
            "evaluation": None,
            "reuse": {
                "event_count": len(cohort_reuses),
                "distinct_source_case_count": len({cid for _, cid in cohort_reuses}),
                "distinct_target_task_count": len(
                    {ev.target_task_key for ev, _ in cohort_reuses}
                ),
            },
        }

    # data_kind == "pilot"
    attempts = db.scalars(
        select(AnswerAttempt).where(
            AnswerAttempt.project_id == project_id,
            AnswerAttempt.data_kind == "pilot",
            AnswerAttempt.protocol_version == proto,
        )
    ).all()
    cohort_attempts = [
        a
        for a in attempts
        if from_dt <= _parse_iso_utc(a.started_at, "started_at") < to_dt
    ]
    baseline_attempts = [a for a in cohort_attempts if a.phase == "baseline"]
    pilot_attempts = [a for a in cohort_attempts if a.phase == "pilot"]

    baseline_methods = {a.method for a in baseline_attempts if a.is_valid}
    if len(baseline_methods) > 1:
        raise ApiError(
            422,
            "VALIDATION_ERROR",
            "Không được gộp nhiều phương pháp baseline trong cùng một protocol_version.",
            [{"field": "protocol_version", "message": "Mixed baseline methods"}],
        )

    base_stats = _summarize_attempts(baseline_attempts)
    pilot_stats = _summarize_attempts(pilot_attempts)
    ratio = None
    if (
        base_stats["mean_seconds"] is not None
        and base_stats["mean_seconds"] > 0
        and pilot_stats["mean_seconds"] is not None
    ):
        ratio = round(
            1.0 - (pilot_stats["mean_seconds"] / base_stats["mean_seconds"]), 4
        )

    valid_pilot_attempt_ids = {
        a.id for a in pilot_attempts if a.is_valid and a.outcome == "completed"
    }
    if valid_pilot_attempt_ids:
        pilot_reuses = db.execute(
            select(ReuseEvent, ReleaseItem.case_id)
            .join(ReleaseItem, ReuseEvent.release_item_id == ReleaseItem.id)
            .where(
                ReleaseItem.project_id == project_id,
                ReuseEvent.data_kind == "pilot",
                ReuseEvent.attempt_id.in_(valid_pilot_attempt_ids),
            )
        ).all()
    else:
        pilot_reuses = []

    return {
        "project_id": project_id,
        "from": _format_utc(from_dt),
        "to": _format_utc(to_dt),
        "data_kind": "pilot",
        "protocol_version": proto,
        "generated_at": _format_utc(generated_at),
        "operational": None,
        "evaluation": {
            "baseline": base_stats,
            "pilot": pilot_stats,
            "time_reduction_ratio": ratio,
        },
        "reuse": {
            "event_count": len(pilot_reuses),
            "distinct_source_case_count": len({cid for _, cid in pilot_reuses}),
            "distinct_target_task_count": len(
                {ev.target_task_key for ev, _ in pilot_reuses}
            ),
        },
    }
