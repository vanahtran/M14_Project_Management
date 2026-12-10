from __future__ import annotations

import hashlib
import json
from typing import Annotated

from fastapi import APIRouter, Depends, Path, Request, Response
from fastapi.responses import FileResponse
from pydantic import ValidationError
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool
from starlette.datastructures import UploadFile

from ..db import get_db
from ..dependencies import get_current_user, require_csrf
from ..errors import ApiError, validation_error
from ..models import Attachment, Project, User
from ..schemas import AttachmentMetadata, CaseFilters, CaseMetadata, CasePatch
from ..services import case_service as service
from ..services.image_service import attachment_path, prepare_images
from ..services.release_service import list_snapshot_cases

router = APIRouter(prefix="/api", tags=["cases"])
Id = Annotated[int, Path(gt=0)]
Db = Annotated[Session, Depends(get_db)]
Actor = Annotated[User, Depends(get_current_user)]


def upload_schema(*, creating: bool) -> dict:
    properties = {
        "images": {"type": "array", "items": {"type": "string", "format": "binary"}}
    }
    if creating:
        properties["metadata"] = {
            "type": "string",
            "description": "JSON theo CaseMetadata trong docs/API.md",
        }
    else:
        properties.update(
            expected_version={"type": "integer", "minimum": 1},
            image_source_ref={"type": "string"},
            image_source_note={"type": "string"},
        )
    return {
        "requestBody": {
            "required": True,
            "content": {
                "multipart/form-data": {
                    "schema": {
                        "type": "object",
                        "required": list(properties),
                        "properties": properties,
                    }
                }
            },
        }
    }


def detail(db, case, user, request):
    return service.case_dto(
        db, case, user, reviews_enabled=request.app.state.capabilities["reviews"]
    )


def parse_filters(request: Request) -> CaseFilters:
    params = request.query_params
    values = {}
    for key in params:
        items = params.getlist(key)
        if key in {"tag", "status"}:
            values[key] = items
        elif len(items) != 1:
            raise ApiError(
                422,
                "VALIDATION_ERROR",
                "Query đơn không được lặp.",
                [{"field": key, "message": "Chỉ nhận một giá trị."}],
            )
        else:
            values[key] = items[0]
    try:
        return CaseFilters.model_validate(values)
    except ValidationError as exc:
        raise validation_error(exc) from None


@router.get("/projects")
def projects(request: Request, db: Db, user: Actor):
    filters = parse_filters(request)
    # This endpoint accepts only pagination, never silently ignores case filters.
    if set(request.query_params) - {"page", "page_size"}:
        raise ApiError(422, "VALIDATION_ERROR", "Project chỉ hỗ trợ page/page_size.")
    total = db.scalar(select(func.count()).select_from(Project))
    items = db.scalars(
        select(Project)
        .order_by(Project.name, Project.id)
        .offset((filters.page - 1) * filters.page_size)
        .limit(filters.page_size)
    ).all()
    return {
        "items": [
            {
                "id": p.id,
                "name": p.name,
                "description": p.description,
                "is_active": p.is_active,
                "current_release_id": p.current_release_id,
            }
            for p in items
        ],
        "page": filters.page,
        "page_size": filters.page_size,
        "total": total,
    }


@router.get("/cases")
def cases(request: Request, db: Db, user: Actor):
    filters = parse_filters(request)
    if filters.scope == "effective" or filters.release_id is not None:
        items, total = list_snapshot_cases(db, filters)
        return {
            "items": items,
            "page": filters.page,
            "page_size": filters.page_size,
            "total": total,
        }
    items, total = service.list_cases(db, filters)
    return {
        "items": [service.case_dto(db, case, user, detail=False) for case in items],
        "page": filters.page,
        "page_size": filters.page_size,
        "total": total,
    }


@router.get("/cases/{case_id}")
def case_detail(case_id: Id, request: Request, db: Db, user: Actor):
    return detail(db, service.get_case(db, case_id), user, request)


async def multipart(request: Request, *, creating: bool):
    if (
        request.headers.get("content-type", "").split(";")[0].lower()
        != "multipart/form-data"
    ):
        raise ApiError(
            415,
            "UNSUPPORTED_MEDIA_TYPE",
            "Gửi metadata và ảnh bằng multipart/form-data.",
        )
    form = await request.form(max_files=5, max_fields=10, max_part_size=64 * 1024)
    try:
        allowed = (
            {"metadata", "images"}
            if creating
            else {"expected_version", "image_source_ref", "image_source_note", "images"}
        )
        if set(form) - allowed:
            raise ApiError(
                422, "VALIDATION_ERROR", "Multipart có trường không được hỗ trợ."
            )
        fields = allowed - {"images"}
        if any(
            len(form.getlist(field)) != 1 or not isinstance(form[field], str)
            for field in fields
        ):
            raise ApiError(
                422, "VALIDATION_ERROR", "Thiếu hoặc trùng trường metadata bắt buộc."
            )
        if creating:
            try:
                raw = json.loads(form["metadata"])
            except (ValueError, TypeError):
                raise ApiError(
                    400, "INVALID_JSON", "metadata phải là một JSON object hợp lệ."
                ) from None
            try:
                metadata = CaseMetadata.model_validate(raw)
            except ValidationError as exc:
                raise validation_error(exc, "metadata") from None
        else:
            raw = {field: form[field] for field in fields}
            version = raw["expected_version"]
            if not version.isascii() or not version.isdecimal():
                raise ApiError(
                    422, "VALIDATION_ERROR", "expected_version phải là số nguyên dương."
                )
            raw["expected_version"] = int(version)
            try:
                metadata = AttachmentMetadata.model_validate(raw)
            except ValidationError as exc:
                raise validation_error(exc) from None
        files = form.getlist("images")
        if any(not isinstance(file, UploadFile) for file in files):
            raise ApiError(422, "VALIDATION_ERROR", "images phải là file ảnh.")
        images = await prepare_images(files, request.app.state.settings)
        return metadata, images
    finally:
        await form.close()


@router.post(
    "/cases",
    status_code=201,
    dependencies=[Depends(require_csrf)],
    openapi_extra=upload_schema(creating=True),
)
async def create_case(request: Request, response: Response, db: Db, user: Actor):
    metadata, images = await multipart(request, creating=True)

    def persist():
        case = service.create_case(
            db,
            user,
            metadata,
            images,
            request.app.state.settings,
            request.state.request_id,
        )
        return detail(db, case, user, request)

    result = await run_in_threadpool(persist)
    response.headers["Location"] = f"/api/cases/{result['id']}"
    return result


@router.patch("/cases/{case_id}", dependencies=[Depends(require_csrf)])
def patch_case(case_id: Id, patch: CasePatch, request: Request, db: Db, user: Actor):
    case = service.update_case(
        db,
        service.get_case(db, case_id),
        user,
        patch,
        request.app.state.settings,
        request.state.request_id,
    )
    return detail(db, case, user, request)


@router.post(
    "/cases/{case_id}/attachments",
    status_code=201,
    dependencies=[Depends(require_csrf)],
    openapi_extra=upload_schema(creating=False),
)
async def attachments(case_id: Id, request: Request, db: Db, user: Actor):
    metadata, images = await multipart(request, creating=False)

    def persist():
        case = service.upload_attachments(
            db,
            service.get_case(db, case_id),
            user,
            metadata,
            images,
            request.app.state.settings,
            request.state.request_id,
        )
        dto = detail(db, case, user, request)
        return {
            "case_id": case.id,
            "row_version": case.row_version,
            "attachments": dto["attachments"],
        }

    return await run_in_threadpool(persist)


@router.get("/attachments/{attachment_id}")
def image(attachment_id: Id, request: Request, db: Db, user: Actor):
    attachment = db.get(Attachment, attachment_id)
    if attachment is None:
        raise ApiError(404, "NOT_FOUND", "Không tìm thấy ảnh.")
    path = attachment_path(
        request.app.state.settings.upload_dir, attachment.storage_key
    )
    if not path.is_file():
        raise ApiError(404, "NOT_FOUND", "Không tìm thấy ảnh.")
    if hashlib.sha256(path.read_bytes()).hexdigest() != attachment.sha256:
        raise ApiError(
            409, "ATTACHMENT_CORRUPTED", "Ảnh lưu trữ không khớp bản đã tải lên."
        )
    return FileResponse(
        path,
        media_type=attachment.mime_type,
        filename=attachment.original_filename,
        content_disposition_type="inline",
        headers={"Cache-Control": "private, no-store"},
    )
