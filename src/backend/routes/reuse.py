"""API routes for T20 reuse events, impacted tasks, and metrics."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request, Response
from sqlalchemy.orm import Session

from ..db import get_db
from ..dependencies import get_current_user, require_csrf, require_reviewer
from ..models import User
from ..reuse_schemas import ReuseEventCreateBody
from ..services.reuse_service import (
    compute_metrics,
    list_impacted_tasks,
    record_reuse_event,
)

router = APIRouter(prefix="/api", tags=["reuse", "metrics"])


@router.post("/reuse-events", status_code=201)
def create_reuse_event_endpoint(
    body: ReuseEventCreateBody,
    request: Request,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
    _: Annotated[None, Depends(require_csrf)],
):
    allowed_hosts = getattr(request.app.state.settings, "cvat_allowed_hosts", None)
    data, created = record_reuse_event(
        db,
        user=user,
        body=body,
        allowed_cvat_hosts=set(allowed_hosts) if allowed_hosts else None,
    )
    if not created:
        response.status_code = 200
    return data


@router.get("/decision-revisions/{revision_id}/impacted-tasks")
def get_impacted_tasks_endpoint(
    revision_id: int,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(require_reviewer)],
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
):
    return list_impacted_tasks(
        db,
        revision_id=revision_id,
        page=page,
        page_size=page_size,
    )


@router.get("/metrics")
def get_metrics_endpoint(
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(require_reviewer)],
    project_id: int = Query(..., gt=0),
    from_ts: str = Query(..., alias="from"),
    to_ts: str = Query(..., alias="to"),
    data_kind: str = Query(default="operational"),
    protocol_version: str | None = Query(default=None),
):
    return compute_metrics(
        db,
        project_id=project_id,
        from_raw=from_ts,
        to_raw=to_ts,
        data_kind=data_kind,
        protocol_version=protocol_version,
    )
