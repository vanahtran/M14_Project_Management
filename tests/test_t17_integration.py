"""T17 after product integration: real cookie/CSRF auth and Tùng's renderers.

Revision setup uses the T09/T10 model fixture here; the review route has its
own T10/T18 integration test. No production auth/review/export/reuse
implementation is replaced by this test.
"""

from dataclasses import replace

from conftest import migrate
from fastapi.testclient import TestClient
from test_cases import create
from test_releases import approve_fixture

from backend.app import create_app
from backend.manage_users import create_user
from backend.models import Attachment, Project, User
from backend.services.export_service import (
    render_release_markdown,
    verify_attachment_bytes,
)
from backend.services.image_service import attachment_path
from backend.services.pdf_export_service import render_release_pdf
from backend.services.release_service import release_items, verify_snapshot_sources

PREFIX = "/api/guideline-releases"
ORIGIN = "http://testserver"
PASSWORD = "t17-integration-test-only"


def login(client, username):
    response = client.post(
        "/api/auth/login", json={"username": username, "password": PASSWORD}
    )
    assert response.status_code == 200, response.text
    assert client.cookies.get("m14_session")
    client.headers.update(
        {"X-CSRF-Token": response.json()["csrf_token"], "Origin": ORIGIN}
    )


def new_draft(client, revision, *, version, previous=None):
    response = client.post(
        PREFIX,
        json={
            "project_id": 1,
            "version_label": version,
            "change_reason": "Kiểm tích hợp T17",
            "guideline_markdown": "# Quy tắc chung\nGiữ bản cũ và nguồn ảnh.",
            "supersedes_release_id": previous,
            "revision_ids": [revision],
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def publish(client, draft, **headers):
    return client.post(
        f"{PREFIX}/{draft['id']}/publish",
        headers=headers,
        json={
            "expected_version": draft["row_version"],
            "expected_current_release_id": draft["supersedes_release_id"],
            "acknowledged_removed_case_ids": [],
        },
    )


def test_t17_real_auth_publish_versions_and_tung_renderer_compatibility(settings):
    settings = replace(settings, app_origin=ORIGIN)
    migrate(settings)
    app = create_app(settings)
    try:
        with app.state.session_factory() as db:
            for username, role in (
                ("annotator", "annotator"),
                ("reviewer", "reviewer"),
            ):
                create_user(
                    db,
                    username=username,
                    display_name=username,
                    role=role,
                    password=PASSWORD,
                )
            db.add(Project(id=1, name="T17 integration"))
            db.commit()
        with TestClient(app) as annotator, TestClient(app) as reviewer:
            login(annotator, "annotator")
            login(reviewer, "reviewer")
            assert (
                "test-user" not in annotator.headers
                and "test-user" not in reviewer.headers
            )
            created = create(annotator)
            assert created.status_code == 201, created.text
            case_id = created.json()["id"]
            revision_one = approve_fixture(app, case_id)
            first_draft = new_draft(reviewer, revision_one, version="v1")
            assert annotator.get(f"{PREFIX}/{first_draft['id']}").status_code == 403
            assert publish(annotator, first_draft).status_code == 403
            assert (
                publish(reviewer, first_draft, **{"X-CSRF-Token": "wrong"}).status_code
                == 403
            )
            assert (
                publish(
                    reviewer, first_draft, Origin="https://other.example"
                ).status_code
                == 403
            )
            unchanged = reviewer.get(f"{PREFIX}/{first_draft['id']}").json()
            assert unchanged == first_draft
            response = publish(reviewer, first_draft)
            assert response.status_code == 200, response.text
            first = response.json()
            first_usable = annotator.get(f"/api/cases/{case_id}").json()[
                "first_usable_at"
            ]
            markdown = render_release_markdown(first)

            def load_image(ref):
                with app.state.session_factory() as db:
                    image = db.get(Attachment, ref.id)
                    return attachment_path(
                        settings.upload_dir, image.storage_key
                    ).read_bytes()

            with app.state.session_factory() as db:
                verify_snapshot_sources(db, release_items(db, first["id"]), settings)
            verify_attachment_bytes(markdown.attachments, load_image)
            pdf = render_release_pdf(first, load_attachment=load_image)
            assert (
                pdf.startswith(b"%PDF")
                and b"/FontFile2" in pdf
                and b"/Subtype /Image" in pdf
            )
            revision_two = approve_fixture(
                app, case_id, decision="Quyết định mới của r2"
            )
            effective = annotator.get("/api/cases?scope=effective").json()["items"][0]
            assert effective["latest_decision"]["id"] == revision_one
            second_draft = new_draft(
                reviewer, revision_two, version="v1.1", previous=first["id"]
            )
            response = publish(reviewer, second_draft)
            assert response.status_code == 200, response.text
            assert (
                response.json()["items"][0]["snapshot"]["decision"][
                    "supersedes_revision_id"
                ]
                == revision_one
            )
            with app.state.session_factory() as db:
                db.get(User, 1).display_name = "Tên annotator mới"
                db.get(User, 2).display_name = "Tên reviewer mới"
                db.get(Project, 1).name = "Tên project mới"
                db.commit()
            old = annotator.get(f"{PREFIX}/{first['id']}").json()
            assert (
                old["items"] == first["items"]
                and old["published_by"] == first["published_by"]
            )
            assert render_release_markdown(old).markdown == markdown.markdown
            detail = annotator.get(f"/api/cases/{case_id}").json()
            assert (
                detail["effective_decision"]["id"] == revision_two
                and detail["first_usable_at"] == first_usable
            )
            capabilities = annotator.get("/api/health").json()["capabilities"]
            assert capabilities == {
                "auth": True,
                "releases": True,
                "reviews": True,
                "exports": True,
                "reuse": False,
                "metrics": False,
            }
            cookie = annotator.cookies.get("m14_session")
            restarted = create_app(settings)
            try:
                with TestClient(restarted) as other:
                    other.cookies.set("m14_session", cookie)
                    assert other.get(f"{PREFIX}/{first['id']}").json() == old
                    assert (
                        other.get("/api/cases?scope=effective").json()["items"][0][
                            "latest_decision"
                        ]["id"]
                        == revision_two
                    )
            finally:
                restarted.state.engine.dispose()
    finally:
        app.state.engine.dispose()
