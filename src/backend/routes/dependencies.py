"""Shared authenticated dependencies for T09/T10/T18 integration."""
from dataclasses import dataclass
from datetime import datetime, timezone

from fastapi import Depends, HTTPException, Request

from backend.routes.auth import COOKIE_NAME
from backend.services.auth_workflow import (
    AuthError, Session, authenticate, authorize_mutation,
)
from backend.services.review_service import Actor


@dataclass(frozen=True)
class AuthDependencies:
    current_session: object
    mutation_actor: object


def create_auth_dependencies(repository_dependency, *, app_origin: str) -> AuthDependencies:
    """Use the same repository and configured origin as create_auth_router.

    The application should provide an exception handler that wraps HTTPException
    into API.md's error envelope. No identity or role comes from request body.
    """
    if not app_origin:
        raise ValueError("APP_ORIGIN is required")

    def current_session(request: Request, repo=Depends(repository_dependency)) -> Session:
        try:
            return authenticate(repo, request.cookies.get(COOKIE_NAME),
                                datetime.now(timezone.utc))
        except AuthError as exc:
            raise HTTPException(status_code=exc.status, detail={"code": exc.code}) from exc

    def mutation_actor(request: Request, session: Session = Depends(current_session)) -> Actor:
        try:
            authorize_mutation(session, request.headers.get("x-csrf-token"),
                               request.headers.get("origin"), app_origin)
        except AuthError as exc:
            raise HTTPException(status_code=exc.status, detail={"code": exc.code}) from exc
        return Actor(id=session.user.id, role=session.user.role)

    return AuthDependencies(current_session=current_session, mutation_actor=mutation_actor)
