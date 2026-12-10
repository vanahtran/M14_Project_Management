"""Explicit local seed import: one SQLite transaction and reversible file copies.

This is an operator service for scripts/import_seed.py, not an HTTP endpoint.
It consumes the existing dry-run normalizer's output and never creates reviews,
revisions, releases, users or sessions.
"""

from __future__ import annotations

import asyncio
import hashlib
import io
import json
from copy import deepcopy
from pathlib import Path
from uuid import uuid4

from pydantic import ValidationError
from sqlalchemy import inspect, select, text
from sqlalchemy.engine import make_url
from starlette.datastructures import Headers, UploadFile

from ..db import make_engine, session_factory, transaction
from ..errors import ApiError
from ..models import ActivityLog, Attachment, EdgeCase, Project, User
from ..schemas import CaseMetadata
from .case_service import get_or_create_project, refresh_search, validate_cvat
from .image_service import FileBatch, attachment_path, prepare_images

IMPORT_KIND = "m14-demo-seed-v1"


class SeedImportError(Exception):
    def __init__(self, code, message, *, case_codes=None):
        super().__init__(message)
        self.code = code
        self.message = message
        self.case_codes = case_codes or []


def _prepare(plan, root, settings):
    if (
        plan.get("errors")
        or not plan.get("cases")
        or any(not case.get("ready") for case in plan["cases"])
    ):
        raise SeedImportError(
            "SEED_INVALID", "Seed có lỗi hoặc không có case sẵn sàng; chưa ghi dữ liệu."
        )
    if any(
        warning["code"] in {"SOURCE_MISSING", "SOURCES_EMPTY"}
        for warning in plan.get("warnings", [])
    ):
        raise SeedImportError(
            "SOURCE_MISSING",
            "Cần nguồn ảnh hợp lệ trong data/SOURCES.md trước khi import.",
        )
    prepared, seen = [], set()
    image_root = (root / "data" / "images").resolve()
    for case in plan["cases"]:
        code = case["case_code"]
        if (
            code in seen
            or len(code) > 40
            or case["status"] != "open"
            or case["data_kind"] != "demo"
        ):
            raise SeedImportError(
                "SEED_INVALID",
                "Case code trùng hoặc seed không ở trạng thái demo/open.",
                case_codes=[code],
            )
        seen.add(code)
        if not 1 <= len(case["project_name"].strip()) <= 100:
            raise SeedImportError(
                "SEED_INVALID", "Tên project cần 1–100 ký tự.", case_codes=[code]
            )
        if not 1 <= len(case["attachments"]) <= settings.max_images:
            raise SeedImportError(
                "SEED_INVALID", "Số ảnh không hợp lệ.", case_codes=[code]
            )
        images = []
        for image in case["attachments"]:
            path = (root / image["path"]).resolve()
            if not path.is_relative_to(image_root):
                raise SeedImportError(
                    "SOURCE_OUTSIDE_DATA",
                    "Ảnh seed phải nằm trong data/images/.",
                    case_codes=[code],
                )
            try:
                with path.open("rb") as source:
                    data = source.read(settings.max_upload_bytes + 1)
                upload = UploadFile(
                    io.BytesIO(data),
                    filename=image["original_filename"],
                    headers=Headers({"content-type": image["mime_type"]}),
                )
                decoded = asyncio.run(prepare_images([upload], settings))[0]
                actual = (
                    len(decoded.data),
                    decoded.sha256,
                    decoded.width,
                    decoded.height,
                    decoded.mime_type,
                )
                expected = (
                    image["size_bytes"],
                    image["sha256"],
                    image["width"],
                    image["height"],
                    image["mime_type"],
                )
                if actual != expected:
                    raise SeedImportError(
                        "SOURCE_CHANGED",
                        "Ảnh đã đổi sau khi lập plan; chạy lại dry-run.",
                        case_codes=[code],
                    )
                # Reuse API validation for case fields, source attribution and URL.
                CaseMetadata(
                    project_id=1,
                    title=case["title"],
                    question=case["question"],
                    description=case["description"],
                    category=case["category"],
                    tags=case["tags"],
                    cvat_url=case["cvat_url"],
                    image_source_ref=image["source_ref"],
                    image_source_note=image["source_note"],
                )
                validate_cvat(case["cvat_url"], settings)
                images.append(decoded)
            except (OSError, ApiError, ValidationError) as exc:
                raise SeedImportError(
                    "SEED_IMAGE_INVALID",
                    "Ảnh hoặc metadata seed không hợp lệ; chưa ghi dữ liệu.",
                    case_codes=[code],
                ) from exc
        prepared.append((deepcopy(case), images))
    return prepared


def _fingerprint(case, user_id):
    value = {"kind": IMPORT_KIND, "owner_id": user_id, "case": case}
    return hashlib.sha256(
        json.dumps(
            value, sort_keys=True, ensure_ascii=False, separators=(",", ":")
        ).encode("utf-8")
    ).hexdigest()


def _check_existing(db, existing, case, fingerprint, settings):
    metadata = existing.import_metadata
    marker = metadata.get("seed_import", {}) if isinstance(metadata, dict) else {}
    if (
        not isinstance(marker, dict)
        or marker.get("kind") != IMPORT_KIND
        or marker.get("fingerprint") != fingerprint
    ):
        raise SeedImportError(
            "SEED_CONFLICT",
            "Mã case đã tồn tại với nguồn/owner khác; không ghi đè.",
            case_codes=[case["case_code"]],
        )
    ids = marker.get("attachment_ids", [])
    if (
        not isinstance(ids, list)
        or len(ids) != len(case["attachments"])
        or any(type(image_id) is not int or image_id < 1 for image_id in ids)
    ):
        raise SeedImportError(
            "SEED_CONFLICT",
            "Metadata import không khớp ảnh đã nhập.",
            case_codes=[case["case_code"]],
        )
    for image_id, source in zip(ids, case["attachments"], strict=True):
        row = db.get(Attachment, image_id)
        try:
            if (
                row is None
                or row.case_id != existing.id
                or row.sha256 != source["sha256"]
                or row.size_bytes != source["size_bytes"]
            ):
                raise ValueError("Attachment metadata differs")
            with attachment_path(settings.upload_dir, row.storage_key).open(
                "rb"
            ) as stored:
                data = stored.read(row.size_bytes + 1)
            if (
                len(data) != row.size_bytes
                or hashlib.sha256(data).hexdigest() != row.sha256
            ):
                raise ValueError("Attachment bytes differ")
        except (OSError, ValueError, ApiError):
            raise SeedImportError(
                "IMPORTED_SOURCE_MISSING",
                "Ảnh đã import bị thiếu/sai hash; cần phục hồi nguồn, không tự tạo bản trùng.",
                case_codes=[case["case_code"]],
            ) from None


def _check_schema(engine):
    schema = inspect(engine)
    required = {
        "alembic_version",
        "users",
        "projects",
        "edge_cases",
        "attachments",
        "activity_logs",
        "guideline_releases",
        "release_items",
    }
    if not required.issubset(schema.get_table_names()) or "current_release_id" not in {
        column["name"] for column in schema.get_columns("projects")
    }:
        raise SeedImportError(
            "SCHEMA_NOT_READY",
            "Chạy Alembic upgrade head trên database đã chọn trước khi import.",
        )
    with engine.connect() as connection:
        if not connection.scalar(
            text("SELECT version_num FROM alembic_version LIMIT 1")
        ):
            raise SeedImportError(
                "SCHEMA_NOT_READY", "Database chưa có mốc migration Alembic hợp lệ."
            )


def import_seed_plan(settings, plan, *, source_root: Path, username: str, apply=False):
    """Validate all inputs first; preview by default, explicitly apply once.

    Reruns compare the stored source fingerprint, preserving later case edits or
    reviews. A changed seed/owner or foreign case-code collision aborts the batch.
    """
    root = Path(source_root).resolve()
    prepared = _prepare(plan, root, settings)
    url = make_url(settings.database_url)
    if (
        url.get_backend_name() != "sqlite"
        or not url.database
        or not Path(url.database).is_file()
    ):
        raise SeedImportError(
            "DATABASE_NOT_FOUND",
            "Chọn file SQLite đã tồn tại và đã migration; công cụ không tự tạo database.",
        )
    engine = make_engine(settings.database_url)
    batch = FileBatch(settings.upload_dir)
    run_id = uuid4().hex
    try:
        _check_schema(engine)
        with session_factory(engine)() as db, transaction(db):
            if apply:
                # Serialize importer instances before looking up case codes.
                db.execute(text("BEGIN IMMEDIATE"))
            user = db.scalar(select(User).where(User.username == username))
            if (
                user is None
                or not user.is_active
                or user.role not in {"annotator", "reviewer"}
            ):
                raise SeedImportError(
                    "USER_NOT_READY",
                    "Chọn username có sẵn, đang hoạt động; importer không tạo user/role.",
                )
            selected = []
            unchanged = []
            # Preflight the whole batch before creating projects or image files.
            for case, images in prepared:
                fingerprint = _fingerprint(case, user.id)
                existing = db.scalar(
                    select(EdgeCase).where(EdgeCase.case_code == case["case_code"])
                )
                if existing is not None:
                    _check_existing(db, existing, case, fingerprint, settings)
                    unchanged.append(
                        {"case_code": case["case_code"], "id": existing.id}
                    )
                else:
                    project = db.scalar(
                        select(Project).where(Project.name == case["project_name"])
                    )
                    if project is not None and not project.is_active:
                        raise SeedImportError(
                            "PROJECT_INACTIVE",
                            "Project không nhận case mới.",
                            case_codes=[case["case_code"]],
                        )
                    selected.append((case, images, fingerprint))
            inserted = []
            if apply:
                for case, images, fingerprint in selected:
                    project = get_or_create_project(db, case["project_name"])
                    if not project.is_active:
                        raise SeedImportError(
                            "PROJECT_INACTIVE",
                            "Project không nhận case mới.",
                            case_codes=[case["case_code"]],
                        )
                    metadata = deepcopy(case["import_metadata"])
                    row = EdgeCase(
                        project_id=project.id,
                        created_by=user.id,
                        case_code=case["case_code"],
                        title=case["title"],
                        description=case["description"],
                        question=case["question"],
                        category=case["category"],
                        tags=case["tags"],
                        cvat_url=case["cvat_url"],
                        source_scene_key=case["source_scene_key"],
                        status="open",
                        data_kind="demo",
                        row_version=1,
                        reference_notes=case["reference_notes"],
                        import_metadata=metadata,
                        search_text="",
                    )
                    row.search_text = refresh_search(row)
                    db.add(row)
                    db.flush()
                    attachments = []
                    for image, original in zip(
                        images, case["attachments"], strict=True
                    ):
                        attachment = Attachment(
                            case_id=row.id,
                            uploaded_by=user.id,
                            storage_key=batch.save(image),
                            original_filename=image.filename,
                            mime_type=image.mime_type,
                            size_bytes=len(image.data),
                            width=image.width,
                            height=image.height,
                            sha256=image.sha256,
                            source_ref=original["source_ref"],
                            source_note=original["source_note"],
                        )
                        db.add(attachment)
                        attachments.append(attachment)
                    db.flush()
                    # Assign a new JSON value; mutating the original dict would
                    # not be tracked by SQLAlchemy's plain JSON column.
                    row.import_metadata = {
                        **metadata,
                        "seed_import": {
                            "kind": IMPORT_KIND,
                            "fingerprint": fingerprint,
                            "attachment_ids": [image.id for image in attachments],
                        },
                    }
                    db.add(
                        ActivityLog(
                            actor_id=user.id,
                            entity_type="edge_case",
                            entity_id=row.id,
                            action="seed_imported",
                            payload={
                                "run_id": run_id,
                                "case_code": row.case_code,
                                "data_kind": "demo",
                            },
                        )
                    )
                    inserted.append(
                        {"case_code": row.case_code, "id": row.id, "action": "inserted"}
                    )
            report = {
                "status": "ok",
                "mode": "apply" if apply else "dry_run",
                "run_id": run_id,
                "total": len(prepared),
                "inserted": len(inserted),
                "would_insert": 0 if apply else len(selected),
                "unchanged": len(unchanged),
                "copied_images": len(batch.created),
                "cvat_pending": plan["summary"]["cvat_pending"],
                "warnings": deepcopy(plan.get("warnings", [])),
                "items": inserted
                + [{**item, "action": "unchanged"} for item in unchanged],
            }
        return report
    except BaseException:
        batch.rollback()
        raise
    finally:
        engine.dispose()
