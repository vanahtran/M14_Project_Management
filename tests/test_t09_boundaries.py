"""Upload/migration/auth integration boundaries with no production auth shortcuts."""

import io
import json
from dataclasses import replace

import pytest
from alembic import command
from alembic.config import Config
from conftest import ROOT
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy import inspect, text
from test_cases import count, create, png

from backend.app import create_app
from backend.db import transaction
from backend.dependencies import configure_auth
from backend.errors import ApiError
from backend.models import ActivityLog, Attachment, EdgeCase
from backend.services.case_service import get_or_create_project
from backend.services.image_service import attachment_path


def request_parts():
    return {
        "metadata": json.dumps(
            {
                "project_id": 1,
                "title": "Test",
                "question": "Question",
                "image_source_ref": "test",
                "image_source_note": "fixture",
            }
        )
    }


def test_health_requires_migration(settings):
    app = create_app(settings)
    with TestClient(app) as client:
        response = client.get("/api/health")
        assert response.status_code == 503
        assert response.json()["error"]["code"] == "SCHEMA_NOT_READY"
        assert client.get("/api/cases").status_code == 401
    app.state.engine.dispose()


def test_health_does_not_claim_other_modules(client):
    result = client.get("/api/health")
    assert result.status_code == 200
    assert result.json()["schema_revision"] == "0001_t09"
    assert result.json()["capabilities"] == {
        "auth": True,
        "reviews": False,
        "releases": False,
        "exports": False,
        "reuse": False,
        "metrics": False,
    }


def test_file_limit_and_actual_stream_limit(client, api):
    original = api.state.settings
    api.state.settings = replace(original, max_upload_bytes=50)
    response = client.post(
        "/api/cases",
        data=request_parts(),
        files={"images": ("large.png", png(), "image/png")},
    )
    assert response.status_code == 413
    api.state.settings = original
    # No Content-Length: the middleware counts streamed bytes rather than trusting headers.
    response = client.post(
        "/api/cases",
        content=iter([b"x" * 1024 * 1024 for _ in range(26)]),
        headers={"Content-Type": "multipart/form-data; boundary=missing"},
    )
    assert response.status_code == 413, response.text
    assert count(api, EdgeCase) == count(api, Attachment) == 0


def test_pixel_limit_and_non_supported_image(client, api):
    original = api.state.settings
    api.state.settings = replace(original, max_image_pixels=100)
    response = client.post(
        "/api/cases",
        data=request_parts(),
        files={"images": ("pixels.png", png(), "image/png")},
    )
    assert (
        response.status_code == 422
        and response.json()["error"]["code"] == "INVALID_IMAGE"
    )
    api.state.settings = original
    buffer = io.BytesIO()
    Image.new("RGB", (10, 10)).save(buffer, format="GIF")
    assert (
        client.post(
            "/api/cases",
            data=request_parts(),
            files={"images": ("file.gif", buffer.getvalue(), "image/gif")},
        ).status_code
        == 415
    )


def test_multipart_missing_duplicate_or_unknown_fields(client, api):
    assert client.post("/api/cases", data=request_parts()).status_code == 415
    assert (
        client.post(
            "/api/cases",
            data=request_parts(),
            files=[("images", (f"{i}.png", png(), "image/png")) for i in range(6)],
        ).status_code
        == 400
    )
    fields = [
        ("metadata", (None, request_parts()["metadata"])),
        ("metadata", (None, request_parts()["metadata"])),
        ("images", ("ok.png", png(), "image/png")),
    ]
    assert client.post("/api/cases", files=fields).status_code == 422
    assert (
        client.post(
            "/api/cases",
            data={**request_parts(), "role": "reviewer"},
            files={"images": ("ok.png", png(), "image/png")},
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/api/cases",
            data={"metadata": "null"},
            files={"images": ("ok.png", png(), "image/png")},
        ).status_code
        == 422
    )
    assert count(api, EdgeCase) == 0


def test_attachment_name_does_not_control_storage_path_and_tampering_detected(
    client, api, settings
):
    response = client.post(
        "/api/cases",
        data=request_parts(),
        files={"images": ("../../unsafe.png", png(), "image/png")},
    )
    assert response.status_code == 201
    image = response.json()["attachments"][0]
    assert image["filename"] == "unsafe.png"
    with api.state.session_factory() as db:
        record = db.get(Attachment, image["id"])
        path = attachment_path(settings.upload_dir, record.storage_key)
        assert path.parent == settings.upload_dir and "unsafe" not in record.storage_key
        path.write_bytes(b"tampered")
    assert client.get(image["url"]).status_code == 409
    path.unlink()
    assert client.get(image["url"]).status_code == 404
    with pytest.raises(ApiError) as error:
        attachment_path(settings.upload_dir, "../../outside")
    assert error.value.status == 404


def test_importer_project_helper_joins_callers_transaction(api):
    with api.state.session_factory() as db:
        with pytest.raises(RuntimeError), transaction(db):
            first = get_or_create_project(db, "Imported-project")
            assert first.id == get_or_create_project(db, " Imported-project ").id
            raise RuntimeError("abort importer")
        assert (
            db.execute(
                text("SELECT COUNT(*) FROM projects WHERE name='Imported-project'")
            ).scalar_one()
            == 0
        )


def test_openapi_describes_multipart_upload(client):
    schema = client.get("/openapi.json").json()
    create_schema = schema["paths"]["/api/cases"]["post"]["requestBody"]["content"][
        "multipart/form-data"
    ]["schema"]
    assert set(create_schema["required"]) == {"metadata", "images"}
    assert create_schema["properties"]["images"]["items"]["format"] == "binary"


def test_database_failure_cleans_uploaded_bytes(client, api, settings):
    # A real DB trigger fails after the file write, exercising commit/flush rollback.
    with api.state.engine.begin() as connection:
        connection.execute(
            text(
                "CREATE TRIGGER fail_attachment BEFORE INSERT ON attachments BEGIN SELECT RAISE(ABORT, 'test rejection'); END"
            )
        )
    response = create(client)
    assert response.status_code == 409
    assert (
        count(api, EdgeCase) == count(api, Attachment) == count(api, ActivityLog) == 0
    )
    assert list(settings.upload_dir.iterdir()) == []


def test_auth_hook_cannot_accidentally_allow_unsafe_writes(client, api, settings):
    api.state.mutation_guard = None
    assert create(client).status_code == 503
    api.state.mutation_guard = lambda request, user: True
    assert create(client).status_code == 403
    with pytest.raises(ValueError):
        create_app(settings, resolve_user_id=lambda request, db: 1)

    async def asynchronous_guard(request, user):
        return None

    with pytest.raises(ValueError):
        configure_auth(
            api,
            resolve_user_id=api.state.identity_resolver,
            require_csrf=asynchronous_guard,
        )


def test_error_envelope_does_not_echo_secrets_and_has_request_id(client):
    response = create(client, password="SECRET_INPUT", token="SECRET_TOKEN")
    assert response.status_code == 422
    assert "SECRET_INPUT" not in response.text and "SECRET_TOKEN" not in response.text
    assert response.json()["error"]["request_id"] == response.headers["x-request-id"]


def test_migration_idempotence_and_empty_database_downgrade(settings):
    config = Config(str(ROOT / "alembic.ini"))
    config.attributes["database_url"] = settings.database_url
    command.upgrade(config, "head")
    command.upgrade(config, "head")
    app = create_app(settings)
    assert {
        "edge_cases",
        "attachments",
        "review_events",
        "decision_revisions",
        "sessions",
    } <= set(inspect(app.state.engine).get_table_names())
    command.check(config)
    command.downgrade(config, "base")
    assert "edge_cases" not in inspect(app.state.engine).get_table_names()
    command.upgrade(config, "head")
    assert "edge_cases" in inspect(app.state.engine).get_table_names()
    app.state.engine.dispose()
