"""T17 API routes. Authentication and CSRF remain Văn's shared dependencies."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy import func, select

from ..dependencies import require_csrf, require_reviewer
from ..errors import ApiError
from ..models import GuidelineRelease, Project, User
from ..release_schemas import ReleaseCreate, ReleasePatch, ReleasePublish
from ..services import release_service as service
from .cases import Actor, Db, Id

router = APIRouter(prefix="/api/guideline-releases", tags=["guideline releases"])
Reviewer = Annotated[User, Depends(require_reviewer)]


@router.get("")
def releases(
    request: Request,
    db: Db,
    user: Actor,
    project_id: Annotated[int | None, Query(gt=0)] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
):
    if any(
        key not in {"project_id", "page", "page_size"}
        or len(request.query_params.getlist(key)) != 1
        for key in request.query_params
    ):
        raise ApiError(422, "VALIDATION_ERROR", "Query không hợp lệ hoặc bị lặp.")
    if project_id is not None and db.get(Project, project_id) is None:
        raise ApiError(404, "NOT_FOUND", "Không tìm thấy project.")
    query = select(GuidelineRelease)
    if project_id is not None:
        query = query.where(GuidelineRelease.project_id == project_id)
    if user.role != "reviewer":
        query = query.where(GuidelineRelease.status == "published")
    total = db.scalar(select(func.count()).select_from(query.subquery()))
    items = db.scalars(
        query.order_by(GuidelineRelease.created_at.desc(), GuidelineRelease.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()
    return {
        "items": [
            service.release_detail(db, item, include_items=False) for item in items
        ],
        "page": page,
        "page_size": page_size,
        "total": total,
    }


@router.get("/{release_id}")
def release(release_id: Id, db: Db, user: Actor):
    return service.release_detail(db, service.get_release(db, release_id, user))


@router.post("", status_code=201, dependencies=[Depends(require_csrf)])
def create(body: ReleaseCreate, request: Request, db: Db, user: Reviewer):
    result = service.create_release(db, body, user, request.state.request_id)
    return service.release_detail(db, result)


@router.patch("/{release_id}", dependencies=[Depends(require_csrf)])
def patch(release_id: Id, body: ReleasePatch, request: Request, db: Db, user: Reviewer):
    result = service.patch_release(db, release_id, body, user, request.state.request_id)
    return service.release_detail(db, result)


@router.post("/{release_id}/publish", dependencies=[Depends(require_csrf)])
def publish(
    release_id: Id, body: ReleasePublish, request: Request, db: Db, user: Reviewer
):
    result = service.publish_release(
        db, release_id, body, user, request.app.state.settings, request.state.request_id
    )
    return service.release_detail(db, result)
