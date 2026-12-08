"""T09 API tests use actual image decoding, SQL transactions and files on disk."""

import hashlib
import io
import json
from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy import func, select, text
from sqlalchemy.exc import IntegrityError

from backend.app import create_app
from backend.db import advance_case_version, transaction, utc_now
from backend.models import (
    ActivityLog,
    Attachment,
    DecisionRevision,
    EdgeCase,
    Project,
    ReviewEvent,
    User,
)
from backend.services.case_service import build_case_snapshot
from backend.services.image_service import FileBatch


def png(color="red"):
    buffer = io.BytesIO()
    Image.new("RGB", (16, 12), color=color).save(buffer, format="PNG")
    return buffer.getvalue()


def create(client, **changes):
    metadata = {
        "project_id": 1,
        "title": "Người bị che khuất",
        "question": "Có cần vẽ bounding box không?",
        "description": "Đối tượng bên đường",
        "category": "occlusion",
        "tags": ["pedestrian", "occlusion"],
        "cvat_url": "https://app.cvat.ai/tasks/7/jobs/12?frame=24",
        "image_source_ref": "test-fixture",
        "image_source_note": "Ảnh do test tự tạo.",
    }
    metadata.update(changes)
    return client.post(
        "/api/cases",
        data={"metadata": json.dumps(metadata)},
        files=[("images", ("example.png", png(), "image/png"))],
    )


def count(api, model):
    with api.state.session_factory() as db:
        return db.scalar(select(func.count()).select_from(model))


def test_create_restart_read_and_original_bytes(client, api, settings):
    response = create(client)
    assert response.status_code == 201, response.text
    case = response.json()
    assert case["status"] == "open" and case["row_version"] == 1
    assert case["case_code"].startswith("CASE-") and isinstance(case["id"], int)
    assert response.headers["location"] == f"/api/cases/{case['id']}"
    assert "reference_notes" not in case
    assert "storage_key" not in json.dumps(case)
    assert count(api, ActivityLog) == 1
    image = client.get(case["attachments"][0]["url"])
    assert image.content == png()
    assert hashlib.sha256(image.content).hexdigest() == case["attachments"][0]["sha256"]
    assert image.headers["cache-control"] == "private, no-store"
    restarted = create_app(
        settings,
        resolve_user_id=api.state.identity_resolver,
        require_csrf=api.state.mutation_guard,
    )
    with TestClient(restarted, headers={"test-user": "1"}) as other:
        assert other.get(f"/api/cases/{case['id']}").json() == case
        assert other.get(case["attachments"][0]["url"]).content == png()
    restarted.state.engine.dispose()


def test_fail_closed_auth_is_not_a_client_role(settings):
    app = create_app(settings)
    with TestClient(app) as client:
        response = client.get(
            "/api/cases", headers={"X-Role": "reviewer", "X-User": "1"}
        )
        assert response.status_code == 401
        assert response.json()["error"]["code"] == "AUTH_REQUIRED"
    app.state.engine.dispose()


def test_auth_inactive_and_missing_csrf_are_blocked(client, api):
    client.headers.pop("X-CSRF-Token")
    assert create(client).status_code == 403
    assert count(api, EdgeCase) == 0
    with api.state.session_factory() as db:
        db.get(User, 1).is_active = False
        db.commit()
    assert client.get("/api/cases").status_code == 401


@pytest.mark.parametrize(
    "changes",
    [
        {"question": "  "},
        {"title": ""},
        {"project_id": True},
        {"created_by": 2},
        {"role": "reviewer"},
        {"tags": [False]},
        {"cvat_url": "https://evil.example/jobs/2?frame=0"},
    ],
)
def test_invalid_metadata_never_writes(client, api, settings, changes):
    response = create(client, **changes)
    assert response.status_code == 422, response.text
    assert response.json()["error"]["fields"]
    assert count(api, EdgeCase) == count(api, Attachment) == 0
    assert not settings.upload_dir.exists()


def test_empty_projects_and_missing_ids(client, api):
    assert client.get("/api/cases").json() == {
        "items": [],
        "total": 0,
        "page": 1,
        "page_size": 20,
    }
    assert client.get("/api/cases/999").status_code == 404
    assert client.get("/api/cases/0").status_code == 422
    assert client.get("/api/attachments/999").status_code == 404
    assert client.get("/api/projects").json()["total"] == 2
    assert create(client, project_id=999).status_code == 404
    with api.state.session_factory() as db:
        db.get(Project, 1).is_active = False
        db.commit()
    assert create(client).status_code == 409


def test_invalid_upload_rolls_back_whole_case(client, api, settings):
    data = {
        "metadata": json.dumps(
            {
                "project_id": 1,
                "title": "Test",
                "question": "Test?",
                "image_source_ref": "test",
                "image_source_note": "fixture",
            }
        )
    }
    response = client.post(
        "/api/cases",
        data=data,
        files=[
            ("images", ("ok.png", png(), "image/png")),
            ("images", ("bad.png", b"not-an-image", "image/png")),
        ],
    )
    assert response.status_code == 422
    assert count(api, EdgeCase) == count(api, Attachment) == 0
    assert not settings.upload_dir.exists()
    assert client.post("/api/cases", json={}).status_code == 415
    assert (
        client.post(
            "/api/cases",
            data={"metadata": "{"},
            files={"images": ("ok.png", png(), "image/png")},
        ).status_code
        == 400
    )
    assert (
        client.post(
            "/api/cases", data=data, files={"images": ("bad.jpg", png(), "image/jpeg")}
        ).status_code
        == 415
    )


def test_file_failure_does_not_leave_rows_or_first_file(
    client, api, settings, monkeypatch
):
    original = FileBatch.save
    calls = 0

    def failing_save(self, image):
        nonlocal calls
        calls += 1
        if calls == 2:
            raise OSError("simulated disk full")
        return original(self, image)

    monkeypatch.setattr(FileBatch, "save", failing_save)
    metadata = {
        "project_id": 1,
        "title": "Test",
        "question": "Question",
        "image_source_ref": "test",
        "image_source_note": "fixture",
    }
    response = client.post(
        "/api/cases",
        data={"metadata": json.dumps(metadata)},
        files=[
            ("images", ("one.png", png(), "image/png")),
            ("images", ("two.png", png("blue"), "image/png")),
        ],
    )
    assert response.status_code == 503
    assert (
        count(api, EdgeCase) == count(api, Attachment) == count(api, ActivityLog) == 0
    )
    assert list(settings.upload_dir.iterdir()) == []


def test_patch_owner_and_compare_and_swap(client, api):
    case = create(client).json()
    url = f"/api/cases/{case['id']}"
    assert (
        client.patch(
            url,
            json={"expected_version": 1, "title": "Mới"},
            headers={"test-user": "3"},
        ).status_code
        == 403
    )
    assert (
        client.patch(
            url,
            json={"expected_version": 1, "title": "Mới"},
            headers={"test-user": "2"},
        ).status_code
        == 403
    )
    good = client.patch(
        url, json={"expected_version": 1, "title": "Mới", "cvat_url": None}
    )
    assert good.status_code == 200 and good.json()["row_version"] == 2
    assert good.json()["cvat_link_status"] == "missing"
    assert (
        client.patch(url, json={"expected_version": 1, "title": "Stale"}).status_code
        == 409
    )
    assert (
        client.patch(url, json={"expected_version": 2, "title": None}).status_code
        == 422
    )
    assert client.patch(url, json={"expected_version": 2}).status_code == 422
    assert (
        client.patch(
            url, json={"expected_version": 2, "status": "resolved"}
        ).status_code
        == 422
    )
    with api.state.session_factory() as db:
        db.get(EdgeCase, case["id"]).status = "resolved"
        db.commit()
    assert (
        client.patch(
            url, json={"expected_version": 2, "title": "After decision"}
        ).status_code
        == 409
    )


def test_concurrent_patch_one_winner(client, api):
    case = create(client).json()

    def patch(title):
        with TestClient(
            api, headers={"test-user": "1", "X-CSRF-Token": "test-only-token"}
        ) as other:
            return other.patch(
                f"/api/cases/{case['id']}", json={"expected_version": 1, "title": title}
            ).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        statuses = list(pool.map(patch, ["First update", "Second update"]))
    assert sorted(statuses) == [200, 409]
    assert client.get(f"/api/cases/{case['id']}").json()["row_version"] == 2


def test_add_attachments_limit_and_version(client, api, settings):
    case = create(client).json()
    url = f"/api/cases/{case['id']}/attachments"
    data = {
        "expected_version": "1",
        "image_source_ref": "test",
        "image_source_note": "fixture",
    }
    response = client.post(
        url,
        data=data,
        files=[("images", (f"{i}.png", png(), "image/png")) for i in range(4)],
    )
    assert response.status_code == 201 and response.json()["row_version"] == 2
    assert len(response.json()["attachments"]) == 5
    assert (
        client.post(
            url, data=data, files={"images": ("extra.png", png(), "image/png")}
        ).status_code
        == 409
    )
    data["expected_version"] = "2"
    assert (
        client.post(
            url, data=data, files={"images": ("extra.png", png(), "image/png")}
        ).status_code
        == 422
    )
    assert count(api, Attachment) == 5
    assert len(list(settings.upload_dir.iterdir())) == 5
    assert client.get(f"/api/cases/{case['id']}").json()["row_version"] == 2


def test_search_unicode_filters_pagination_and_literal_wildcards(client, api):
    first = create(
        client, title="ĐƯỜNG có người", tags=["Pedestrian", "pedestrian", "occlusion"]
    ).json()
    create(client, title="Xe ở xa", project_id=2, tags=["vehicle"])
    create(client, title="Mốc 100%_x", tags=["occlusion"])
    result = client.get(
        "/api/cases",
        params=[
            ("q", "duong nguoi"),
            ("tag", "pedestrian"),
            ("tag", "occlusion"),
            ("status", "open"),
            ("project_id", "1"),
        ],
    ).json()
    assert result["total"] == 1 and result["items"][0]["id"] == first["id"]
    assert client.get("/api/cases?q=%25_x").json()["total"] == 1
    assert client.get("/api/cases?tag=trian").json()["total"] == 0
    page = client.get("/api/cases?page=2&page_size=2").json()
    assert len(page["items"]) == 1 and page["total"] == 3
    assert client.get("/api/cases?page=100").json()["items"] == []
    for query in (
        "page_size=101",
        "status=approved",
        "project=legacy",
        "sort=drop_table",
        "page=1&page=2",
    ):
        assert client.get("/api/cases?" + query).status_code == 422
    assert client.get("/api/cases?release_id=1").status_code == 409
    assert (
        client.get("/api/cases?scope=effective").json()["error"]["code"]
        == "FEATURE_NOT_READY"
    )
    assert client.get("/api/cases?project_id=999").status_code == 404


def test_reference_notes_hidden_and_latest_revision_search(client, api):
    case_id = create(client).json()["id"]
    with api.state.session_factory() as db:
        case = db.get(EdgeCase, case_id)
        case.reference_notes = {"reference_answer": "SECRET_REFERENCE"}
        case.import_metadata = {"cvat_link_pending": "TBD_PENDING_T07"}
        snapshot = build_case_snapshot(db, case, db.get(User, 2))
        assert "reference_notes" not in snapshot and "password_hash" not in json.dumps(
            snapshot
        )
        event = ReviewEvent(
            case_id=case_id,
            actor_id=2,
            action="approve",
            reason="Lý do",
            from_status="open",
            to_status="resolved",
        )
        db.add(event)
        db.flush()
        db.add(
            DecisionRevision(
                case_id=case_id,
                review_event_id=event.id,
                revision_no=1,
                decision_text="Quyết định khác biệt",
                rationale="Căn cứ",
                guideline_ref="R01",
                approved_by=2,
                case_snapshot=snapshot,
            )
        )
        db.commit()
    assert "SECRET_REFERENCE" not in client.get(f"/api/cases/{case_id}").text
    assert client.get("/api/cases?q=SECRET_REFERENCE").json()["total"] == 0
    assert (
        client.get(f"/api/cases/{case_id}", headers={"test-user": "2"}).json()[
            "reference_notes"
        ]["reference_answer"]
        == "SECRET_REFERENCE"
    )
    found = client.get("/api/cases?q=quyet dinh khac").json()
    assert found["total"] == 1
    assert found["items"][0]["latest_decision"]["publication_status"] == "unpublished"
    with api.state.session_factory() as db:
        with pytest.raises(IntegrityError):
            db.execute(
                text("UPDATE decision_revisions SET decision_text = 'overwrite'")
            )
            db.commit()
        db.rollback()
        with pytest.raises(IntegrityError):
            db.execute(text("DELETE FROM review_events"))
            db.commit()


def test_foreign_keys_restrict_invalid_creator_and_cas_helper(client, api):
    case = create(client).json()
    with api.state.session_factory() as db:
        assert db.scalar(text("PRAGMA foreign_keys")) == 1
        with transaction(db):
            assert advance_case_version(db, case["id"], 1, first_decided_at=utc_now())
        with transaction(db):
            assert not advance_case_version(db, case["id"], 1, status="resolved")
        with pytest.raises(IntegrityError):
            db.execute(text("UPDATE edge_cases SET created_by=999"))
            db.commit()


def test_no_repo_files_or_unimplemented_routes_exposed(client):
    for path in (
        "/data/pilot/gold_answers.json",
        "/.env",
        "/work/test.db",
        "/api/cases/1/reviews",
        "/api/reuse-events",
    ):
        assert client.get(path).status_code == 404
