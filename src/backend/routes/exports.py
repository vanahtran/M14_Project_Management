"""T18 export router factory; storage/auth dependencies come from T09/T17."""
from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse, Response

from backend.services.cvat_url import allowed_hosts_from_env
from backend.services.export_service import (
    ExportError, render_release_markdown, verify_attachment_bytes,
)
from backend.services.pdf_export_service import render_release_pdf


def create_export_router(repository_dependency, authenticated_user):
    """Repository must implement get_release(id) and load_attachment(ref).

    get_release returns the immutable ReleaseDetail DTO or None; attachment
    loader returns bytes or None. Authentication is mandatory for both formats.
    """
    router = APIRouter()

    @router.get("/guideline-releases/{release_id}/export")
    def export_release(release_id: int, format: str = Query("markdown"),
                       user=Depends(authenticated_user),
                       repo=Depends(repository_dependency)):
        if format not in ("markdown", "pdf"):
            return JSONResponse(status_code=422, content={"error": {
                "code": "VALIDATION_ERROR", "message": "Format phải là markdown hoặc pdf."
            }})
        release = repo.get_release(release_id)
        if release is None:
            return JSONResponse(status_code=404, content={"error": {
                "code": "NOT_FOUND", "message": "Không tìm thấy release."
            }})
        try:
            hosts = allowed_hosts_from_env()
            rendered = render_release_markdown(release, allowed_cvat_hosts=hosts)
            if format == "pdf":
                content = render_release_pdf(
                    release, load_attachment=repo.load_attachment, allowed_cvat_hosts=hosts
                )
                filename = rendered.filename[:-3] + ".pdf"
                media_type = "application/pdf"
            else:
                verify_attachment_bytes(rendered.attachments, repo.load_attachment)
                content = rendered.markdown.encode("utf-8")
                filename = rendered.filename
                media_type = "text/markdown"
        except ExportError as error:
            return JSONResponse(status_code=error.http_status, content={"error": {
                "code": error.code, "message": error.message
            }})
        return Response(content=content, media_type=media_type, headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Cache-Control": "private, no-store",
        })

    return router
