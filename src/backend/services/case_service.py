"""Case persistence, query semantics, DTOs and snapshot handoff for T10."""

from __future__ import annotations

from uuid import uuid4

from sqlalchemy import exists, func, literal, select
from sqlalchemy.orm import Session

from ..config import Settings
from ..db import advance_case_version, normalize_search, transaction, utc_now
from ..errors import ApiError
from ..models import ActivityLog, Attachment, DecisionRevision, EdgeCase, Project, User
from ..schemas import AttachmentMetadata, CaseFilters, CaseMetadata, CasePatch
from .cvat_url import parse_cvat_url
from .image_service import FileBatch, PreparedImage
from .release_service import effective_decision, publication_status


def get_case(db: Session, case_id: int) -> EdgeCase:
    case = db.get(EdgeCase, case_id)
    if case is None:
        raise ApiError(404, "NOT_FOUND", "Không tìm thấy case.")
    return case


def get_or_create_project(db: Session, name: str) -> Project:
    """T12 importer helper: uses the caller's transaction, never commits itself."""
    if not isinstance(name, str) or not 1 <= len(name.strip()) <= 100:
        raise ApiError(
            422, "VALIDATION_ERROR", "Tên project phải có từ 1 đến 100 ký tự."
        )
    name = name.strip()
    project = db.scalar(select(Project).where(Project.name == name))
    if project is None:
        project = Project(name=name)
        db.add(project)
        db.flush()
    return project


def validate_cvat(value: str | None, settings: Settings) -> None:
    if value is not None:
        result = parse_cvat_url(value, settings.cvat_allowed_hosts)
        if not result.ok:
            raise ApiError(
                422,
                "VALIDATION_ERROR",
                "Link CVAT không hợp lệ.",
                [{"field": "cvat_url", "message": result.message}],
            )


def require_editable(case: EdgeCase, user: User, expected_version: int) -> None:
    if case.created_by != user.id:
        raise ApiError(403, "FORBIDDEN", "Chỉ người tạo được sửa nội dung case.")
    if case.status not in {"open", "needs_info"}:
        raise ApiError(
            409, "INVALID_STATE", "Case không còn ở trạng thái cho phép sửa."
        )
    if case.row_version != expected_version:
        raise ApiError(
            409, "VERSION_CONFLICT", "Case đã thay đổi. Hãy tải lại trước khi sửa."
        )


def refresh_search(case: EdgeCase) -> str:
    return normalize_search(
        f"{case.case_code} {case.title} {case.description} {case.question}"
    )


def attachment_dto(image: Attachment) -> dict:
    return {
        "id": image.id,
        "filename": image.original_filename,
        "mime_type": image.mime_type,
        "size_bytes": image.size_bytes,
        "width": image.width,
        "height": image.height,
        "sha256": image.sha256,
        "url": f"/api/attachments/{image.id}",
        "source_ref": image.source_ref,
        "source_note": image.source_note,
    }


def latest_revision(db: Session, case_id: int) -> DecisionRevision | None:
    return db.scalar(
        select(DecisionRevision)
        .where(DecisionRevision.case_id == case_id)
        .order_by(DecisionRevision.revision_no.desc())
        .limit(1)
    )


def case_dto(
    db: Session, case: EdgeCase, user: User, *, detail=True, reviews_enabled=False
) -> dict:
    project = db.get(Project, case.project_id)
    images = db.scalars(
        select(Attachment).where(Attachment.case_id == case.id).order_by(Attachment.id)
    ).all()
    revision = latest_revision(db, case.id)
    decision = None
    if revision:
        approver = db.get(User, revision.approved_by)
        decision = {
            "id": revision.id,
            "case_id": case.id,
            "revision_no": revision.revision_no,
            "decision_text": revision.decision_text,
            "rationale": revision.rationale,
            "guideline_ref": revision.guideline_ref,
            "approved_by": {"id": approver.id, "display_name": approver.display_name},
            "approved_at": revision.approved_at,
            "supersedes_revision_id": revision.supersedes_revision_id,
            "publication_status": publication_status(db, revision.id, project.current_release_id),
        }
    effective = effective_decision(db, case.id, project.current_release_id)
    result = {
        "id": case.id,
        "case_code": case.case_code,
        "project": {"id": project.id, "name": project.name},
        "title": case.title,
        "question": case.question,
        "category": case.category,
        "tags": case.tags,
        "status": case.status,
        "row_version": case.row_version,
        "data_kind": case.data_kind,
        "created_at": case.created_at,
        "updated_at": case.updated_at,
        "latest_decision": decision,
        "effective_decision": effective,
    }
    if not detail:
        return {
            **result,
            "thumbnail_url": f"/api/attachments/{images[0].id}" if images else None,
            "selected_release_id": None,
        }
    owner = db.get(User, case.created_by)
    editable = case.created_by == user.id and case.status in {"open", "needs_info"}
    result.update(
        description=case.description,
        cvat_url=case.cvat_url,
        cvat_link_status="provided"
        if case.cvat_url
        else (
            "pending_verification"
            if (case.import_metadata or {}).get("cvat_link_pending")
            else "missing"
        ),
        source_scene_key=case.source_scene_key,
        created_by={"id": owner.id, "display_name": owner.display_name},
        attachments=[attachment_dto(image) for image in images],
        first_decided_at=case.first_decided_at,
        first_usable_at=case.first_usable_at,
        permissions={
            "can_edit": editable,
            "can_resubmit": reviews_enabled
            and editable
            and case.status == "needs_info",
            "can_review": reviews_enabled
            and user.role == "reviewer"
            and user.id != case.created_by
            and case.status != "rejected",
            "can_reuse": False,
        },
    )
    if user.role == "reviewer":
        result["reference_notes"] = case.reference_notes
    return result


def build_case_snapshot(db: Session, case: EdgeCase, approved_by: User) -> dict:
    """Tùng calls this before inserting a revision, within his transaction."""
    dto = case_dto(db, case, approved_by)
    return {
        "schema_version": 1,
        "case_code": case.case_code,
        "project_id": case.project_id,
        "project_name": dto["project"]["name"],
        "title": case.title,
        "description": case.description,
        "question": case.question,
        "category": case.category,
        "tags": list(case.tags),
        "cvat_url": case.cvat_url,
        "source_scene_key": case.source_scene_key,
        "data_kind": case.data_kind,
        "created_at": case.created_at,
        "updated_at": case.updated_at,
        "created_by": dict(dto["created_by"]),
        "approved_by": {"id": approved_by.id, "display_name": approved_by.display_name},
        "attachments": [dict(image) for image in dto["attachments"]],
    }


def add_attachments(db, batch, case, user, images, source_ref, source_note):
    for image in images:
        key = batch.save(image)
        db.add(
            Attachment(
                case_id=case.id,
                uploaded_by=user.id,
                storage_key=key,
                original_filename=image.filename,
                mime_type=image.mime_type,
                size_bytes=len(image.data),
                width=image.width,
                height=image.height,
                sha256=image.sha256,
                source_ref=source_ref,
                source_note=source_note,
            )
        )


def audit(db, user, case, action, request_id):
    db.add(
        ActivityLog(
            actor_id=user.id,
            entity_type="edge_case",
            entity_id=case.id,
            action=action,
            payload={"request_id": request_id, "row_version": case.row_version},
        )
    )


def create_case(
    db: Session,
    user: User,
    metadata: CaseMetadata,
    images: list[PreparedImage],
    settings: Settings,
    request_id: str,
) -> EdgeCase:
    project = db.get(Project, metadata.project_id)
    if project is None:
        raise ApiError(404, "NOT_FOUND", "Không tìm thấy project.")
    if not project.is_active:
        raise ApiError(409, "INVALID_STATE", "Project không nhận case mới.")
    validate_cvat(metadata.cvat_url, settings)
    values = metadata.model_dump(exclude={"image_source_ref", "image_source_note"})
    case = EdgeCase(
        **values,
        case_code="CASE-" + uuid4().hex[:16].upper(),
        created_by=user.id,
        source_scene_key="image:" + images[0].sha256,
        status="open",
        row_version=1,
        search_text="",
        created_at=utc_now(),
        updated_at=utc_now(),
        data_kind="operational",
    )
    case.search_text = refresh_search(case)
    batch = FileBatch(settings.upload_dir)
    try:
        with transaction(db):
            db.add(case)
            db.flush()
            add_attachments(
                db,
                batch,
                case,
                user,
                images,
                metadata.image_source_ref,
                metadata.image_source_note,
            )
            audit(db, user, case, "case_created", request_id)
    except BaseException:
        batch.rollback()
        raise
    return case


def update_case(
    db: Session,
    case: EdgeCase,
    user: User,
    patch: CasePatch,
    settings: Settings,
    request_id: str,
) -> EdgeCase:
    require_editable(case, user, patch.expected_version)
    values = patch.model_dump(exclude_unset=True, exclude={"expected_version"})
    if "cvat_url" in values:
        validate_cvat(values["cvat_url"], settings)
    text_fields = {
        name: values.get(name, getattr(case, name))
        for name in ("title", "description", "question")
    }
    values["search_text"] = normalize_search(
        " ".join([case.case_code, *text_fields.values()])
    )
    with transaction(db):
        if not advance_case_version(db, case.id, patch.expected_version, **values):
            raise ApiError(409, "VERSION_CONFLICT", "Case đã thay đổi. Hãy tải lại.")
        db.refresh(case)
        audit(db, user, case, "case_updated", request_id)
    return case


def upload_attachments(
    db: Session,
    case: EdgeCase,
    user: User,
    metadata: AttachmentMetadata,
    images: list[PreparedImage],
    settings: Settings,
    request_id: str,
) -> EdgeCase:
    require_editable(case, user, metadata.expected_version)
    batch = FileBatch(settings.upload_dir)
    try:
        with transaction(db):
            if not advance_case_version(db, case.id, metadata.expected_version):
                raise ApiError(
                    409, "VERSION_CONFLICT", "Case đã thay đổi. Hãy tải lại."
                )
            count = db.scalar(
                select(func.count())
                .select_from(Attachment)
                .where(Attachment.case_id == case.id)
            )
            if count + len(images) > settings.max_images:
                raise ApiError(
                    422, "VALIDATION_ERROR", "Case chỉ được có tối đa 5 ảnh."
                )
            add_attachments(
                db,
                batch,
                case,
                user,
                images,
                metadata.image_source_ref,
                metadata.image_source_note,
            )
            db.refresh(case)
            audit(db, user, case, "attachments_added", request_id)
    except BaseException:
        batch.rollback()
        raise
    return case


def list_cases(db: Session, filters: CaseFilters) -> tuple[list[EdgeCase], int]:
    if filters.project_id is not None and db.get(Project, filters.project_id) is None:
        raise ApiError(404, "NOT_FOUND", "Không tìm thấy project.")
    if filters.scope == "effective" or filters.release_id is not None:
        raise ApiError(
            409, "FEATURE_NOT_READY", "Lọc theo guideline chỉ có sau khi tích hợp T17."
        )
    latest = (
        select(DecisionRevision.id)
        .where(DecisionRevision.case_id == EdgeCase.id)
        .order_by(DecisionRevision.revision_no.desc())
        .limit(1)
        .correlate(EdgeCase)
        .scalar_subquery()
    )
    query = select(EdgeCase).outerjoin(DecisionRevision, DecisionRevision.id == latest)
    for column, value in (
        (EdgeCase.project_id, filters.project_id),
        (EdgeCase.category, filters.category),
        (EdgeCase.data_kind, filters.data_kind),
    ):
        if value is not None:
            query = query.where(column == value)
    if filters.status:
        query = query.where(EdgeCase.status.in_(filters.status))
    for tag in filters.tag:
        entries = func.json_each(EdgeCase.tags).table_valued("value")
        query = query.where(
            exists(
                select(literal(1)).select_from(entries).where(entries.c.value == tag)
            )
        )
    search = (
        EdgeCase.search_text
        + " "
        + func.m14_normalize(
            func.coalesce(DecisionRevision.decision_text, "")
            + " "
            + func.coalesce(DecisionRevision.rationale, "")
        )
    )
    for token in normalize_search(filters.q).split():
        escaped = token.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        query = query.where(search.like("%" + escaped + "%", escape="\\"))
    total = db.scalar(select(func.count()).select_from(query.subquery()))
    ascending = filters.sort == "created_at_asc"
    column = (
        EdgeCase.updated_at
        if filters.sort == "updated_at_desc"
        else EdgeCase.created_at
    )
    query = query.order_by(
        column.asc() if ascending else column.desc(),
        EdgeCase.id.asc() if ascending else EdgeCase.id.desc(),
    )
    items = db.scalars(
        query.offset((filters.page - 1) * filters.page_size).limit(filters.page_size)
    ).all()
    return list(items), total
