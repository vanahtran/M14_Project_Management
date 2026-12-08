"""Real cookie login and persistent SQLite auth, without test identity headers."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from typing import Annotated

import pytest
from argon2 import PasswordHasher
from conftest import migrate
from fastapi import Depends
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from test_cases import create

from backend.app import create_app
from backend.auth import auth_repository, timestamp
from backend.manage_users import create_user
from backend.models import Project, User, UserSession
from backend.routes.dependencies import create_auth_dependencies

PASSWORD = "integration-test-password"
ORIGIN = "http://testserver"


@pytest.fixture
def real_auth(settings):
    settings = replace(settings, app_origin=ORIGIN)
    migrate(settings)
    app = create_app(settings)
    with app.state.session_factory() as db:
        for username, role in [("annotator", "annotator"), ("reviewer", "reviewer")]:
            create_user(
                db,
                username=username,
                display_name=username,
                role=role,
                password=PASSWORD,
            )
        db.add(Project(id=1, name="Auth test"))
        db.commit()
    yield app, settings
    app.state.engine.dispose()


def sign_in(client, username="annotator"):
    response = client.post(
        "/api/auth/login", json={"username": username, "password": PASSWORD}
    )
    assert response.status_code == 200, response.text
    return response


def test_cookie_persists_after_restart_and_authenticates_case_api(real_auth):
    app, settings = real_auth
    with TestClient(app) as client:
        assert client.get("/api/projects").status_code == 401
        response = sign_in(client)
        token = client.cookies.get("m14_session")
        csrf = response.json()["csrf_token"]
        cookie = response.headers["set-cookie"].lower()
        assert (
            "httponly" in cookie
            and "samesite=lax" in cookie
            and "max-age=28800" in cookie
        )
        assert "password_hash" not in response.text and token not in response.text
        assert response.headers["cache-control"] == "no-store"
        with app.state.session_factory() as db:
            record = db.scalar(select(UserSession))
            assert record.token_hash != token and record.csrf_token == csrf
            assert PasswordHasher().verify(
                db.get(User, record.user_id).password_hash, PASSWORD
            )
        assert client.get("/api/auth/me").json()["csrf_token"] == csrf
        assert client.get("/api/projects").status_code == 200
        assert create(client).status_code == 403
        client.headers["X-CSRF-Token"] = csrf
        created = create(client)
        assert created.status_code == 201, created.text
        case_id = created.json()["id"]
        capabilities = client.get("/api/health").json()["capabilities"]
        assert (
            capabilities["auth"]
            and not capabilities["reviews"]
            and not capabilities["exports"]
        )
        # New app instance reads the same persisted cookie/session/case.
        restarted = create_app(settings)
        try:
            with TestClient(restarted) as other:
                other.cookies.set("m14_session", token)
                assert other.get("/api/auth/me").json()["csrf_token"] == csrf
                assert other.get(f"/api/cases/{case_id}").status_code == 200
        finally:
            restarted.state.engine.dispose()


def test_logout_revokes_only_current_session_and_blocks_replay(real_auth):
    app, _ = real_auth
    with TestClient(app) as first, TestClient(app) as second:
        csrf = sign_in(first).json()["csrf_token"]
        token = first.cookies.get("m14_session")
        sign_in(second)
        assert first.post("/api/auth/logout").status_code == 403
        assert first.get("/api/auth/me").status_code == 200
        response = first.post("/api/auth/logout", headers={"X-CSRF-Token": csrf})
        assert (
            response.status_code == 204
            and "max-age=0" in response.headers["set-cookie"].lower()
        )
        first.cookies.set("m14_session", token)
        assert first.get("/api/auth/me").status_code == 401
        assert first.get("/api/cases").status_code == 401
        assert second.get("/api/auth/me").status_code == 200


@pytest.mark.parametrize("state", ["expired", "revoked", "inactive", "tampered"])
def test_real_session_rejected_by_auth_and_case_routes(real_auth, state):
    app, _ = real_auth
    with TestClient(app) as client:
        sign_in(client)
        with app.state.session_factory() as db:
            record = db.scalar(select(UserSession))
            if state == "expired":
                record.created_at = timestamp(datetime.now(UTC) - timedelta(hours=10))
                record.expires_at = timestamp(datetime.now(UTC) - timedelta(hours=2))
            elif state == "revoked":
                record.revoked_at = timestamp(datetime.now(UTC))
            elif state == "inactive":
                db.get(User, record.user_id).is_active = False
            db.commit()
        if state == "tampered":
            client.cookies.clear()
            client.cookies.set("m14_session", "forged-session-token")
        assert client.get("/api/auth/me").status_code == 401
        assert (
            client.get(
                "/api/cases", headers={"X-User": "2", "X-Role": "reviewer"}
            ).status_code
            == 401
        )


def test_csrf_origin_and_server_role_with_existing_tung_dependencies(real_auth):
    app, _ = real_auth
    # A probe demonstrates compatibility with Tùng's dependency factory without
    # registering or changing his review/export endpoints or repositories.
    dependencies = create_auth_dependencies(auth_repository, app_origin=ORIGIN)

    @app.post("/auth-probe")
    def mutation_probe(actor: Annotated[object, Depends(dependencies.mutation_actor)]):
        return {"id": actor.id, "role": actor.role}

    # Probe routes must precede the static mount.
    app.router.routes.insert(0, app.router.routes.pop())
    with TestClient(app) as client:
        csrf = sign_in(client).json()["csrf_token"]
        client.headers["X-CSRF-Token"] = csrf
        assert create(client, title="Blocked", role="reviewer").status_code == 422
        assert create(client).status_code == 201
        client.headers["Origin"] = "https://untrusted.example"
        assert create(client).status_code == 403
        assert client.post("/api/auth/logout").status_code == 403
        assert client.post("/auth-probe").status_code == 403
        client.headers["Origin"] = ORIGIN
        assert client.post("/auth-probe").json()["role"] == "annotator"
        draft = {
            "project_id": 1,
            "version_label": "v1",
            "change_reason": "Auth test",
            "guideline_markdown": "# Test",
            "revision_ids": [],
        }
        assert (
            client.post(
                "/api/guideline-releases", json=draft, headers={"X-Role": "reviewer"}
            ).status_code
            == 403
        )
        with app.state.session_factory() as db:
            db.scalar(
                select(User).where(User.username == "annotator")
            ).role = "reviewer"
            db.commit()
        assert client.post("/api/guideline-releases", json=draft).status_code == 201
        assert client.post("/auth-probe").json()["role"] == "reviewer"


def test_bad_login_inputs_and_credentials_leave_no_session(real_auth):
    app, _ = real_auth
    with TestClient(app) as client:
        for username in ["missing", "annotator"]:
            response = client.post(
                "/api/auth/login", json={"username": username, "password": "wrong"}
            )
            assert response.status_code == 401
            assert response.json()["error"]["code"] == "INVALID_CREDENTIALS"
            assert (
                response.json()["error"]["request_id"]
                == response.headers["x-request-id"]
            )
            assert "wrong" not in response.text
        for payload in [
            [],
            {"username": "annotator", "password": PASSWORD, "role": "reviewer"},
            {"username": "a" * 65, "password": PASSWORD},
            {"username": "annotator", "password": "x" * 1025},
        ]:
            assert client.post("/api/auth/login", json=payload).status_code == 422
        assert client.post("/api/auth/login", content="not json").status_code == 415
        assert (
            client.post(
                "/api/auth/login",
                content="{",
                headers={"Content-Type": "application/json"},
            ).status_code
            == 422
        )
        assert (
            client.post(
                "/api/auth/login",
                json={"username": "annotator", "password": PASSWORD},
                headers={"Origin": "https://untrusted.example"},
            ).status_code
            == 403
        )
        with app.state.session_factory() as db:
            assert db.scalar(select(func.count()).select_from(UserSession)) == 0


def test_https_cookie_and_no_automatic_accounts(settings):
    settings = replace(settings, app_origin="https://testserver")
    migrate(settings)
    app = create_app(settings)
    try:
        with app.state.session_factory() as db:
            assert db.scalar(select(func.count()).select_from(User)) == 0
            create_user(
                db,
                username="reviewer",
                display_name="Reviewer",
                role="reviewer",
                password=PASSWORD,
            )
            with pytest.raises(ValueError, match="already exists"):
                create_user(
                    db,
                    username="reviewer",
                    display_name="Changed",
                    role="annotator",
                    password=PASSWORD,
                )
        with TestClient(app, base_url="https://testserver") as client:
            response = sign_in(client, "reviewer")
            assert "secure" in response.headers["set-cookie"].lower()
            assert client.get("/api/auth/me").status_code == 200
    finally:
        app.state.engine.dispose()


@pytest.mark.parametrize(
    "origin",
    [
        "https://example.test/",
        "https://user:pass@example.test",
        "file:///tmp",
        "https://example.test:bad",
    ],
)
def test_invalid_origin_fails_at_configuration(settings, origin):
    with pytest.raises(ValueError):
        replace(settings, app_origin=origin)
