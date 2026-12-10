"""T18 export router factory; storage/auth dependencies come from T09/T17."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import JSONResponse, Response

from backend.services.cvat_url import allowed_hosts_from_env
from backend.services.export_service import (
    ExportError,
    render_release_markdown,
    verify_attachment_bytes,
)
from backend.services.pdf_export_service import render_release_pdf


def create_export_router(
    repository_dependency, authenticated_user, *, allowed_cvat_hosts=None
):
    """Repository must implement get_release(id) and load_attachment(ref).

    get_release returns the immutable ReleaseDetail DTO or None; attachment
    loader returns bytes or None. Authentication is mandatory for both formats.
    Pass the application's CVAT allowlist when integrating; standalone callers
    retain the environment fallback for backwards compatibility.
    """
    router = APIRouter()
    UserDep = Annotated[object, Depends(authenticated_user)]
    RepoDep = Annotated[object, Depends(repository_dependency)]

    def error(request, status, code, message):
        return JSONResponse(
            status_code=status,
            content={
                "error": {
                    "code": code,
                    "message": message,
                    "fields": [],
                    "request_id": getattr(request.state, "request_id", "unknown"),
                }
            },
        )

    @router.get("/guideline-releases/{release_id}/export")
    def export_release(
        release_id: int,
        request: Request,
        user: UserDep,
        repo: RepoDep,
        format: Annotated[str, Query()] = "markdown",
    ):
        if format not in ("markdown", "pdf"):
            return error(
                request,
                422,
                "VALIDATION_ERROR",
                "Format phải là markdown hoặc pdf.",
            )
        try:
            release = repo.get_release(release_id)
        except ExportError as exc:
            return error(request, exc.http_status, exc.code, exc.message)
        if release is None:
            return error(request, 404, "NOT_FOUND", "Không tìm thấy release.")
        try:
            hosts = (
                allowed_cvat_hosts
                if allowed_cvat_hosts is not None
                else allowed_hosts_from_env()
            )
            rendered = render_release_markdown(release, allowed_cvat_hosts=hosts)
            if format == "pdf":
                content = render_release_pdf(
                    release,
                    load_attachment=repo.load_attachment,
                    allowed_cvat_hosts=hosts,
                )
                filename = rendered.filename[:-3] + ".pdf"
                media_type = "application/pdf"
            else:
                verify_attachment_bytes(rendered.attachments, repo.load_attachment)
                content = rendered.markdown.encode("utf-8")
                filename = rendered.filename
                media_type = "text/markdown"
        except ExportError as exc:
            return error(request, exc.http_status, exc.code, exc.message)
        return Response(
            content=content,
            media_type=media_type,
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
                "Cache-Control": "private, no-store",
            },
        )

    return router
