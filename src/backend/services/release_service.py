"""T17 full releases, frozen snapshots and atomic publication (no auth/review/reuse implementation)."""

import hashlib
from copy import deepcopy

from sqlalchemy import delete, exists, func, literal, select, update

from ..db import normalize_search, transaction, utc_now
from ..errors import ApiError
from ..models import (
    ActivityLog,
    Attachment,
    DecisionRevision,
    EdgeCase,
    GuidelineRelease,
    Project,
    ReleaseItem,
    ReviewEvent,
)
from .image_service import attachment_path

CASE_FIELDS = (
    "case_code",
    "project_id",
    "project_name",
    "title",
    "description",
    "question",
    "category",
    "tags",
    "cvat_url",
    "source_scene_key",
    "data_kind",
    "created_at",
    "updated_at",
)
IMAGE_FIELDS = (
    "id",
    "filename",
    "mime_type",
    "size_bytes",
    "width",
    "height",
    "sha256",
    "url",
    "source_ref",
    "source_note",
)


def get_release(db, release_id, user=None):
    release = db.get(GuidelineRelease, release_id)
    if release is None:
        raise ApiError(404, "NOT_FOUND", "Không tìm thấy bản guideline.")
    if user is not None and release.status == "draft" and user.role != "reviewer":
        raise ApiError(403, "FORBIDDEN", "Chỉ reviewer được xem bản nháp.")
    return release


def release_items(db, release_id):
    return list(
        db.scalars(
            select(ReleaseItem)
            .where(ReleaseItem.release_id == release_id)
            .order_by(ReleaseItem.case_id)
        )
    )


def release_detail(db, release, *, include_items=True):
    """Shared public DTO for Hòa/Tùng; never joins mutable case/user content."""
    project = db.get(Project, release.project_id)
    result = {
        "id": release.id,
        "project_id": release.project_id,
        "version_label": release.version_label,
        "status": release.status,
        "row_version": release.row_version,
        "change_reason": release.change_reason,
        "guideline_markdown": release.guideline_markdown,
        "supersedes_release_id": release.supersedes_release_id,
        "created_by": {"id": release.created_by, "display_name": release.creator_name},
        "created_at": release.created_at,
        "published_by": {
            "id": release.published_by,
            "display_name": release.publisher_name,
        }
        if release.published_by
        else None,
        "published_at": release.published_at,
        "is_current": project.current_release_id == release.id,
    }
    if include_items:
        result["items"] = [
            {
                "id": item.id,
                "case_id": item.case_id,
                "revision_id": item.revision_id,
                "snapshot": deepcopy(item.snapshot_json),
            }
            for item in release_items(db, release.id)
        ]
    return result


def _identity(value, expected_id):
    if (
        not isinstance(value, dict)
        or value.get("id") != expected_id
        or not isinstance(value.get("display_name"), str)
        or not value["display_name"].strip()
    ):
        raise ApiError(
            409,
            "SNAPSHOT_INVALID",
            "Revision thiếu danh tính đã lưu tại thời điểm duyệt.",
        )
    return {"id": expected_id, "display_name": value["display_name"]}


def _snapshot_image(image):
    result = {key: image[key] for key in IMAGE_FIELDS}
    if (
        any(
            type(result[key]) is not int or result[key] <= 0
            for key in ("id", "size_bytes", "width", "height")
        )
        or result["mime_type"] not in {"image/png", "image/jpeg"}
        or any(
            not isinstance(result[key], str) or not result[key].strip()
            for key in ("filename", "sha256", "source_ref", "source_note")
        )
        or len(result["sha256"]) != 64
        or any(char not in "0123456789abcdef" for char in result["sha256"])
        or result["url"] != f"/api/attachments/{result['id']}"
    ):
        raise ValueError("invalid snapshot attachment")
    return result


def revision_snapshot(db, revision, project_id):
    case = db.get(EdgeCase, revision.case_id)
    event = db.get(ReviewEvent, revision.review_event_id)
    if (
        case.project_id != project_id
        or event.case_id != case.id
        or event.action != "approve"
        or event.actor_id != revision.approved_by
        or event.to_status != "resolved"
    ):
        raise ApiError(
            422, "INVALID_REVISION", "Revision phải được duyệt và thuộc đúng project."
        )
    source = revision.case_snapshot
    if (
        not isinstance(source, dict)
        or source.get("schema_version") != 1
        or source.get("project_id") != project_id
    ):
        raise ApiError(
            409, "SNAPSHOT_INVALID", "Revision không có snapshot T09 hợp lệ."
        )
    try:
        frozen_case = {key: deepcopy(source[key]) for key in CASE_FIELDS}
        frozen_case["creator"] = _identity(source["created_by"], case.created_by)
        frozen_case["attachments"] = [
            _snapshot_image(image) for image in source["attachments"]
        ]
        approver = _identity(source["approved_by"], revision.approved_by)
        valid = (
            all(
                isinstance(frozen_case[key], str) and frozen_case[key].strip()
                for key in (
                    "case_code",
                    "project_name",
                    "title",
                    "question",
                    "created_at",
                    "updated_at",
                )
            )
            and isinstance(frozen_case["tags"], list)
            and all(isinstance(tag, str) for tag in frozen_case["tags"])
            and frozen_case["data_kind"] in {"demo", "operational", "pilot"}
            and 1 <= len(frozen_case["attachments"]) <= 5
            and all(
                isinstance(value, str) and value.strip()
                for value in (
                    revision.decision_text,
                    revision.rationale,
                    revision.guideline_ref,
                )
            )
        )
        if not valid:
            raise ValueError("invalid snapshot")
    except (KeyError, TypeError, ValueError):
        raise ApiError(
            409, "SNAPSHOT_INVALID", "Snapshot của revision thiếu nội dung hoặc ảnh."
        ) from None
    return {
        "schema_version": 1,
        "case": frozen_case,
        "decision": {
            "id": revision.id,
            "case_id": revision.case_id,
            "revision_no": revision.revision_no,
            "decision_text": revision.decision_text,
            "rationale": revision.rationale,
            "guideline_ref": revision.guideline_ref,
            "approved_by": approver,
            "approved_at": revision.approved_at,
            "supersedes_revision_id": revision.supersedes_revision_id,
        },
    }


def _replace_items(db, release, revision_ids):
    selected = []
    cases = set()
    for revision_id in revision_ids:
        revision = db.get(DecisionRevision, revision_id)
        if revision is None:
            raise ApiError(
                422, "INVALID_REVISION", "Revision chưa được duyệt hoặc không tồn tại."
            )
        if revision.case_id in cases:
            raise ApiError(
                422,
                "INVALID_REVISION",
                "Mỗi case chỉ được có một revision trong release.",
            )
        cases.add(revision.case_id)
        snapshot = revision_snapshot(db, revision, release.project_id)
        case, decision = snapshot["case"], snapshot["decision"]
        selected.append(
            ReleaseItem(
                release_id=release.id,
                project_id=release.project_id,
                case_id=revision.case_id,
                revision_id=revision.id,
                snapshot_json=snapshot,
                search_text=normalize_search(
                    " ".join(
                        str(case[key])
                        for key in ("case_code", "title", "description", "question")
                    )
                    + " "
                    + decision["decision_text"]
                    + " "
                    + decision["rationale"]
                ),
            )
        )
    db.execute(delete(ReleaseItem).where(ReleaseItem.release_id == release.id))
    db.add_all(selected)
    db.flush()


def _audit(db, release, user, action, request_id, **payload):
    db.add(
        ActivityLog(
            actor_id=user.id,
            entity_type="guideline_release",
            entity_id=release.id,
            action=action,
            payload={
                "request_id": request_id,
                "row_version": release.row_version,
                **payload,
            },
        )
    )


def create_release(db, body, user, request_id):
    with transaction(db):
        project = db.get(Project, body.project_id)
        if project is None:
            raise ApiError(404, "NOT_FOUND", "Không tìm thấy project.")
        if body.supersedes_release_id is not None:
            previous = get_release(db, body.supersedes_release_id)
            if previous.project_id != project.id or previous.status != "published":
                raise ApiError(
                    422,
                    "INVALID_RELEASE",
                    "Bản thay thế phải đã phát hành trong cùng project.",
                )
        release = GuidelineRelease(
            **body.model_dump(exclude={"revision_ids"}),
            created_by=user.id,
            creator_name=user.display_name,
        )
        db.add(release)
        db.flush()
        _replace_items(db, release, body.revision_ids)
        _audit(db, release, user, "release_created", request_id)
    return release


def _claim_draft(db, release_id, expected_version):
    # First DML obtains SQLite's writer lock before reading current pointer/latest
    # revisions. Concurrent publishers serialize and cannot both advance it.
    claimed = db.execute(
        update(GuidelineRelease)
        .where(
            GuidelineRelease.id == release_id,
            GuidelineRelease.status == "draft",
            GuidelineRelease.row_version == expected_version,
        )
        .values(row_version=GuidelineRelease.row_version + 1)
        .execution_options(synchronize_session=False)
    )
    db.expire_all()
    release = get_release(db, release_id)
    if release.status == "published":
        raise ApiError(
            409,
            "IMMUTABLE_RELEASE",
            "Bản đã phát hành không thể sửa hoặc phát hành lại.",
        )
    if claimed.rowcount != 1:
        raise ApiError(409, "VERSION_CONFLICT", "Bản nháp đã thay đổi. Hãy tải lại.")
    return release


def patch_release(db, release_id, body, user, request_id):
    with transaction(db):
        release = _claim_draft(db, release_id, body.expected_version)
        changes = body.model_dump(
            exclude_unset=True, exclude={"expected_version", "revision_ids"}
        )
        for key, value in changes.items():
            setattr(release, key, value)
        if "revision_ids" in body.model_fields_set:
            _replace_items(db, release, body.revision_ids)
        _audit(db, release, user, "release_updated", request_id)
    return release


def verify_snapshot_sources(db, items, settings):
    """Shared with Tùng's export adapter: checks stored id/hash and actual bytes."""
    for item in items:
        for image in item.snapshot_json["case"]["attachments"]:
            row = db.get(Attachment, image["id"])
            try:
                if (
                    row is None
                    or row.case_id != item.case_id
                    or row.sha256 != image["sha256"]
                ):
                    raise ValueError("attachment mismatch")
                data = attachment_path(
                    settings.upload_dir, row.storage_key
                ).read_bytes()
                if (
                    len(data) != image["size_bytes"]
                    or hashlib.sha256(data).hexdigest() != image["sha256"]
                ):
                    raise ValueError("attachment bytes mismatch")
            except (OSError, ValueError, ApiError):
                raise ApiError(
                    409,
                    "SNAPSHOT_SOURCE_MISSING",
                    "Ảnh snapshot bị thiếu hoặc sai hash.",
                ) from None


def publish_release(db, release_id, body, user, settings, request_id):
    with transaction(db):
        release = _claim_draft(db, release_id, body.expected_version)
        project = db.get(Project, release.project_id)
        current = project.current_release_id
        if (
            body.expected_current_release_id != current
            or release.supersedes_release_id != current
        ):
            raise ApiError(
                409,
                "RELEASE_NOT_CURRENT",
                "Bản hiện hành đã thay đổi. Hãy tạo draft từ bản hiện hành.",
            )
        items = release_items(db, release.id)
        if not items or not release.guideline_markdown.strip():
            raise ApiError(
                422,
                "VALIDATION_ERROR",
                "Release cần nội dung guideline và ít nhất một case.",
            )
        case_ids = {item.case_id for item in items}
        previous_ids = (
            {item.case_id for item in release_items(db, current)} if current else set()
        )
        removed = sorted(previous_ids - case_ids)
        if set(body.acknowledged_removed_case_ids) != set(removed):
            raise ApiError(
                409,
                "REMOVAL_ACK_REQUIRED",
                "Cần xác nhận đúng các case bị bỏ khỏi bản trước.",
                [
                    {
                        "field": "acknowledged_removed_case_ids",
                        "message": "Cần xác nhận đúng tập ID này.",
                        "required_case_ids": removed,
                    }
                ],
            )
        for item in items:
            latest = db.scalar(
                select(DecisionRevision.id)
                .where(DecisionRevision.case_id == item.case_id)
                .order_by(DecisionRevision.revision_no.desc())
                .limit(1)
            )
            if latest != item.revision_id:
                raise ApiError(
                    409,
                    "REVISION_NOT_LATEST",
                    "Có revision mới hơn; hãy cập nhật toàn bộ danh sách draft.",
                )
            # Revalidate the frozen source, never rebuild from the live case.
            expected = revision_snapshot(
                db, db.get(DecisionRevision, item.revision_id), project.id
            )
            if expected != item.snapshot_json:
                raise ApiError(
                    409,
                    "SNAPSHOT_INVALID",
                    "Snapshot draft không khớp revision đã duyệt.",
                )
        verify_snapshot_sources(db, items, settings)
        now = utc_now()
        # _claim_draft expired the identity map. Resolve the actor before making
        # the publication row dirty, so lazy loading cannot autoflush half of it.
        publisher_id, publisher_name = user.id, user.display_name
        release.status = "published"
        release.published_by = publisher_id
        release.publisher_name = publisher_name
        release.published_at = now
        db.flush()  # pointer trigger requires its target to be published already
        result = db.execute(
            update(Project)
            .where(Project.id == project.id, Project.current_release_id == current)
            .values(current_release_id=release.id)
            .execution_options(synchronize_session=False)
        )
        if result.rowcount != 1:
            raise ApiError(409, "RELEASE_NOT_CURRENT", "Bản hiện hành vừa thay đổi.")
        db.execute(
            update(EdgeCase)
            .where(EdgeCase.id.in_(case_ids), EdgeCase.first_usable_at.is_(None))
            .values(first_usable_at=now)
            .execution_options(synchronize_session=False)
        )
        _audit(
            db,
            release,
            user,
            "release_published",
            request_id,
            previous_release_id=current,
            removed_case_ids=removed,
        )
        db.flush()
        db.expire_all()
    return db.get(GuidelineRelease, release_id)


def publication_status(db, revision_id, current_release_id):
    if current_release_id is not None and db.scalar(
        select(ReleaseItem.id)
        .where(
            ReleaseItem.release_id == current_release_id,
            ReleaseItem.revision_id == revision_id,
        )
        .limit(1)
    ):
        return "current"
    published = db.scalar(
        select(ReleaseItem.id)
        .join(GuidelineRelease, GuidelineRelease.id == ReleaseItem.release_id)
        .where(
            ReleaseItem.revision_id == revision_id,
            GuidelineRelease.status == "published",
        )
        .limit(1)
    )
    return "historical" if published else "unpublished"


def effective_decision(db, case_id, current_release_id):
    if current_release_id is None:
        return None
    item = db.scalar(
        select(ReleaseItem).where(
            ReleaseItem.case_id == case_id, ReleaseItem.release_id == current_release_id
        )
    )
    if item is None:
        return None
    release = db.get(GuidelineRelease, item.release_id)
    return {
        **deepcopy(item.snapshot_json["decision"]),
        "publication_status": "current",
        "release_id": release.id,
        "release_item_id": item.id,
        "version_label": release.version_label,
    }


def snapshot_case_dto(db, item, *, historical):
    case, decision = (
        item.snapshot_json["case"],
        deepcopy(item.snapshot_json["decision"]),
    )
    effective = None
    if historical:
        project = db.get(Project, item.project_id)
        decision["publication_status"] = publication_status(
            db, item.revision_id, project.current_release_id
        )
    else:
        # Use the release selected for this response, even if another publisher
        # advances the pointer while the response is being assembled.
        release = db.get(GuidelineRelease, item.release_id)
        decision["publication_status"] = "current"
        effective = {
            **deepcopy(decision),
            "release_id": item.release_id,
            "release_item_id": item.id,
            "version_label": release.version_label,
        }
    return {
        "id": item.case_id,
        "case_code": case["case_code"],
        "project": {"id": item.project_id, "name": case["project_name"]},
        "title": case["title"],
        "question": case["question"],
        "category": case["category"],
        "tags": case["tags"],
        "data_kind": case["data_kind"],
        "status": "resolved",
        "row_version": None,
        "created_at": case["created_at"],
        "updated_at": decision["approved_at"],
        "thumbnail_url": case["attachments"][0]["url"],
        "latest_decision": decision,
        "effective_decision": effective,
        "selected_release_id": item.release_id,
    }


def list_snapshot_cases(db, filters):
    if filters.project_id is not None and db.get(Project, filters.project_id) is None:
        raise ApiError(404, "NOT_FOUND", "Không tìm thấy project.")
    query = select(ReleaseItem).join(
        GuidelineRelease, GuidelineRelease.id == ReleaseItem.release_id
    )
    query = query.where(GuidelineRelease.status == "published")
    if filters.release_id is not None:
        if filters.project_id is None or filters.scope != "all":
            raise ApiError(
                422, "VALIDATION_ERROR", "release_id cần project_id và scope=all."
            )
        release = get_release(db, filters.release_id)
        if release.project_id != filters.project_id:
            raise ApiError(
                422, "INVALID_RELEASE", "Release không thuộc project đã chọn."
            )
        if release.status != "published":
            raise ApiError(
                409, "RELEASE_NOT_PUBLISHED", "Chỉ tìm thư viện từ bản đã phát hành."
            )
        query = query.where(ReleaseItem.release_id == release.id)
    else:
        # Freeze selected IDs once: count and page must use the same immutable
        # releases when a publish occurs between these SQL statements.
        pointers = select(Project.current_release_id).where(
            Project.current_release_id.is_not(None)
        )
        if filters.project_id is not None:
            pointers = pointers.where(Project.id == filters.project_id)
        selected_ids = list(db.scalars(pointers))
        query = query.where(ReleaseItem.release_id.in_(selected_ids))
    if filters.project_id is not None:
        query = query.where(ReleaseItem.project_id == filters.project_id)
    for field in ("category", "data_kind"):
        if (value := getattr(filters, field)) is not None:
            query = query.where(
                func.json_extract(ReleaseItem.snapshot_json, "$.case." + field) == value
            )
    if filters.status and "resolved" not in filters.status:
        query = query.where(literal(False))
    for tag in filters.tag:
        entries = func.json_each(ReleaseItem.snapshot_json, "$.case.tags").table_valued(
            "value"
        )
        query = query.where(
            exists(
                select(literal(1)).select_from(entries).where(entries.c.value == tag)
            )
        )
    for token in normalize_search(filters.q).split():
        escaped = token.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        query = query.where(
            ReleaseItem.search_text.like("%" + escaped + "%", escape="\\")
        )
    total = db.scalar(select(func.count()).select_from(query.subquery()))
    key = (
        "$.decision.approved_at"
        if filters.sort == "updated_at_desc"
        else "$.case.created_at"
    )
    column = func.json_extract(ReleaseItem.snapshot_json, key)
    asc = filters.sort == "created_at_asc"
    query = query.order_by(
        column.asc() if asc else column.desc(),
        ReleaseItem.case_id.asc() if asc else ReleaseItem.case_id.desc(),
    )
    items = db.scalars(
        query.offset((filters.page - 1) * filters.page_size).limit(filters.page_size)
    ).all()
    return [
        snapshot_case_dto(db, item, historical=filters.release_id is not None)
        for item in items
    ], total
