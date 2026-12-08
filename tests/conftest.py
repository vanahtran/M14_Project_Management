"""Real migrated SQLite fixtures. Auth adapters below exist only in test processes."""

from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient

from backend.app import create_app
from backend.config import Settings
from backend.errors import ApiError
from backend.models import Project, User

ROOT = Path(__file__).resolve().parents[1]


def migrate(settings):
    config = Config(str(ROOT / "alembic.ini"))
    config.attributes["database_url"] = settings.database_url
    command.upgrade(config, "head")


def test_identity(request, db):
    user = request.headers.get("test-user")
    if not user or not user.isdecimal():
        raise ApiError(401, "AUTH_REQUIRED", "Test requires a test identity.")
    return int(user)


def test_csrf(request, user):
    if request.headers.get("X-CSRF-Token") != "test-only-token":
        raise ApiError(403, "CSRF_FAILED", "Test CSRF rejected.")


@pytest.fixture
def settings(tmp_path):
    return Settings(
        database_url=f"sqlite:///{(tmp_path / 'test.db').as_posix()}",
        upload_dir=tmp_path / "uploads",
    )


@pytest.fixture
def api(settings):
    migrate(settings)
    app = create_app(settings, resolve_user_id=test_identity, require_csrf=test_csrf)
    with app.state.session_factory() as db:
        db.add_all(
            [
                User(
                    id=1,
                    username="test_one",
                    display_name="Người tạo",
                    password_hash="not-a-login-credential",
                    role="annotator",
                ),
                User(
                    id=2,
                    username="test_two",
                    display_name="Reviewer",
                    password_hash="not-a-login-credential",
                    role="reviewer",
                ),
                User(
                    id=3,
                    username="test_three",
                    display_name="Người khác",
                    password_hash="not-a-login-credential",
                    role="annotator",
                ),
                Project(id=1, name="ADAS-Test"),
                Project(id=2, name="Other"),
            ]
        )
        db.commit()
    yield app
    app.state.engine.dispose()


@pytest.fixture
def client(api):
    with TestClient(
        api, headers={"test-user": "1", "X-CSRF-Token": "test-only-token"}
    ) as client:
        yield client
