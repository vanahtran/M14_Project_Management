"""Composition point for T09: register only after wiring real repositories."""
from fastapi import APIRouter

from backend.routes.auth import create_auth_router
from backend.routes.dependencies import create_auth_dependencies
from backend.routes.exports import create_export_router
from backend.routes.reviews import create_review_router


def create_tung_router(*, auth_repository, review_repository, export_repository,
                       password_verifier, dummy_hash: str, app_origin: str,
                       cookie_secure: bool = True) -> APIRouter:
    """All repository arguments are FastAPI dependency callables.

    Review repository transaction and all auth/session checks are mandatory;
    this function deliberately supplies no database or demo accounts.
    """
    deps = create_auth_dependencies(auth_repository, app_origin=app_origin)
    router = APIRouter(prefix="/api")
    router.include_router(create_auth_router(
        auth_repository, password_verifier, dummy_hash=dummy_hash,
        app_origin=app_origin, cookie_secure=cookie_secure,
    ))
    router.include_router(create_review_router(
        review_repository, deps.mutation_actor, deps.current_session
    ))
    router.include_router(create_export_router(export_repository, deps.current_session))
    return router
