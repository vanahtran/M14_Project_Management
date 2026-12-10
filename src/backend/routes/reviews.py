"""T10 router factory. T09 must provide session/CSRF and repository adapters."""

from dataclasses import asdict
from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, StrictInt, StrictStr

from backend.services.review_service import Actor, ReviewError, ReviewRequest
from backend.services.review_workflow import (
    ReviewCaseNotFound,
    execute_review,
    get_review_history,
    resubmit_case,
)


class ReviewBody(BaseModel):
    expected_version: StrictInt
    action: StrictStr
    reason: StrictStr
    decision_text: StrictStr | None = None
    guideline_ref: StrictStr | None = None
    supersedes_revision_id: StrictInt | None = None
    change_reason: StrictStr | None = None

    model_config = ConfigDict(extra="forbid")


class ResubmitBody(BaseModel):
    expected_version: StrictInt

    model_config = ConfigDict(extra="forbid")


def create_review_router(
    repository_dependency,
    authenticated_mutation_actor,
    authenticated_user,
):
    """Actor dependency MUST authenticate and enforce CSRF/Origin server-side.

    Repository dependency must provide an atomic transaction/CAS implementation;
    no mock/default authentication is supplied. Register under /api.
    """
    router = APIRouter()
    ActorDep = Annotated[Actor, Depends(authenticated_mutation_actor)]
    UserDep = Annotated[object, Depends(authenticated_user)]
    RepoDep = Annotated[object, Depends(repository_dependency)]

    def error_response(request, error):
        request_id = getattr(request.state, "request_id", "unknown")
        if isinstance(error, ReviewCaseNotFound):
            return JSONResponse(
                status_code=404,
                content={
                    "error": {
                        "code": "NOT_FOUND",
                        "message": "Không tìm thấy case.",
                        "fields": [],
                        "request_id": request_id,
                    }
                },
            )
        return JSONResponse(
            status_code=error.http_status,
            content={
                "error": {
                    "code": error.code,
                    "message": error.message,
                    "fields": [],
                    "request_id": request_id,
                }
            },
        )

    @router.get("/cases/{case_id}/history")
    def history(
        case_id: int,
        request: Request,
        user: UserDep,
        repo: RepoDep,
        page: Annotated[int, Query(ge=1)] = 1,
        page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    ):
        try:
            return get_review_history(
                repo, case_id, page=page, page_size=page_size
            )
        except (ReviewCaseNotFound, ReviewError) as error:
            return error_response(request, error)

    @router.post("/cases/{case_id}/resubmit")
    def resubmit(
        case_id: int,
        body: ResubmitBody,
        request: Request,
        actor: ActorDep,
        repo: RepoDep,
    ):
        try:
            return resubmit_case(
                repo,
                case_id,
                actor,
                body.expected_version,
                now=datetime.now(UTC),
            )
        except (ReviewCaseNotFound, ReviewError) as error:
            return error_response(request, error)

    @router.post("/cases/{case_id}/reviews", status_code=201)
    def review_case(
        case_id: int,
        body: ReviewBody,
        request: Request,
        actor: ActorDep,
        repo: RepoDep,
    ):
        try:
            result = execute_review(
                repo,
                case_id,
                actor,
                ReviewRequest(**body.model_dump()),
                now=datetime.now(UTC),
            )
            return asdict(result)
        except (ReviewCaseNotFound, ReviewError) as error:
            return error_response(request, error)

    return router
