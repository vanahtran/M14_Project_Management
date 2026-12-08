"""T10 router factory. T09 must provide session/CSRF and repository adapters."""
from dataclasses import asdict
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, StrictInt, StrictStr

from backend.services.review_service import Actor, ReviewError, ReviewRequest
from backend.services.review_workflow import (
    ReviewCaseNotFound, execute_review, get_review_history, resubmit_case,
)


class ReviewBody(BaseModel):
    expected_version: StrictInt
    action: StrictStr
    reason: StrictStr
    decision_text: Optional[StrictStr] = None
    guideline_ref: Optional[StrictStr] = None
    supersedes_revision_id: Optional[StrictInt] = None
    change_reason: Optional[StrictStr] = None

    class Config:
        extra = "forbid"


class ResubmitBody(BaseModel):
    expected_version: StrictInt

    class Config:
        extra = "forbid"


def create_review_router(repository_dependency, authenticated_mutation_actor,
                         authenticated_user):
    """Actor dependency MUST authenticate and enforce CSRF/Origin server-side.

    Repository dependency must provide an atomic transaction/CAS implementation;
    no mock/default authentication is supplied. Register under /api.
    """
    router = APIRouter()

    def error_response(error):
        if isinstance(error, ReviewCaseNotFound):
            return JSONResponse(status_code=404, content={"error": {
                "code": "NOT_FOUND", "message": "Không tìm thấy case."
            }})
        return JSONResponse(status_code=error.http_status, content={"error": {
            "code": error.code, "message": error.message
        }})

    @router.get("/cases/{case_id}/history")
    def history(case_id: int, page: int = Query(1, ge=1),
                page_size: int = Query(20, ge=1, le=100),
                user=Depends(authenticated_user), repo=Depends(repository_dependency)):
        try:
            return get_review_history(repo, case_id, page=page, page_size=page_size)
        except (ReviewCaseNotFound, ReviewError) as error:
            return error_response(error)

    @router.post("/cases/{case_id}/resubmit")
    def resubmit(case_id: int, body: ResubmitBody,
                 actor: Actor = Depends(authenticated_mutation_actor),
                 repo=Depends(repository_dependency)):
        try:
            return resubmit_case(repo, case_id, actor, body.expected_version,
                                 now=datetime.now(timezone.utc))
        except (ReviewCaseNotFound, ReviewError) as error:
            return error_response(error)

    @router.post("/cases/{case_id}/reviews", status_code=201)
    def review_case(
        case_id: int,
        body: ReviewBody,
        actor: Actor = Depends(authenticated_mutation_actor),
        repo=Depends(repository_dependency),
    ):
        try:
            result = execute_review(
                repo, case_id, actor, ReviewRequest(**(
                    body.model_dump() if hasattr(body, "model_dump") else body.dict()
                )),
                now=datetime.now(timezone.utc),
            )
            return asdict(result)
        except (ReviewCaseNotFound, ReviewError) as error:
            return error_response(error)

    return router
