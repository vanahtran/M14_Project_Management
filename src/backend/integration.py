"""Register T10/T18 routes on the T09/T17 application.

Authentication, sessions and CSRF come from Văn's ``install_auth`` adapter.
T17 release APIs and T18 export share the same authenticated user dependency.
"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .db import get_db
from .dependencies import get_current_user, require_csrf
from .models import User
from .routes.exports import create_export_router
from .routes.reviews import create_review_router
from .services.review_repository import SQLiteReviewRepository
from .services.review_service import Actor
from .services.sqlite_export_repository import SQLiteExportRepository


def install_review_export(app) -> None:
    """Include review/export routes once the real T09/T17 adapters exist."""
    settings = app.state.settings

    def review_repository(
        db: Annotated[Session, Depends(get_db)],
    ) -> SQLiteReviewRepository:
        return SQLiteReviewRepository(db, settings)

    def export_repository(
        db: Annotated[Session, Depends(get_db)],
    ) -> SQLiteExportRepository:
        return SQLiteExportRepository(db, settings)

    def mutation_actor(
        user: Annotated[User, Depends(get_current_user)],
        _csrf: Annotated[None, Depends(require_csrf)],
    ) -> Actor:
        return Actor(id=user.id, role=user.role)

    router = APIRouter(prefix="/api")
    router.include_router(
        create_review_router(review_repository, mutation_actor, get_current_user)
    )
    router.include_router(
        create_export_router(
            export_repository,
            get_current_user,
            allowed_cvat_hosts=settings.cvat_allowed_hosts,
        )
    )
    app.include_router(router)
    app.state.capabilities["reviews"] = True
    app.state.capabilities["exports"] = True
