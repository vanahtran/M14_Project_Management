"""Regressions from Minh's review of PR #14; real SQLite, auth and image bytes."""

from contextlib import contextmanager
from dataclasses import replace

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from test_cases import create, png
from test_t10_t18_integration import REVIEW_BODY, build_app, login, new_draft, publish

from backend.models import ActivityLog, Attachment, DecisionRevision, ReviewEvent
from backend.services.image_service import attachment_path


@contextmanager
def authenticated_clients(settings):
    app, settings = build_app(
        settings, (("annotator", "annotator"), ("reviewer", "reviewer"))
    )
    try:
        with TestClient(app) as author, TestClient(app) as reviewer:
            login(author, "annotator")
            login(reviewer, "reviewer")
            yield app, settings, author, reviewer
    finally:
        app.state.engine.dispose()


def damage_image(app, settings, case_id, damage, *, index=0):
    with app.state.session_factory() as db:
        images = db.scalars(
            select(Attachment)
            .where(Attachment.case_id == case_id)
            .order_by(Attachment.id)
        ).all()
        path = attachment_path(settings.upload_dir, images[index].storage_key)
    if damage == "missing":
        path.unlink()
    else:
        data = bytearray(path.read_bytes())
        data[-1] ^= 1  # Same size: rejection must check the SHA-256, not just length.
        path.write_bytes(data)


def count(db, model, case_id):
    return db.scalar(
        select(func.count()).select_from(model).where(model.case_id == case_id)
    )


@pytest.mark.parametrize("damage", ["missing", "hash_mismatch"])
@pytest.mark.parametrize("image_index", [0, 1])
def test_first_approve_checks_every_source_and_rolls_back(
    settings, damage, image_index
):
    with authenticated_clients(settings) as (app, configured, author, reviewer):
        created = create(author)
        assert created.status_code == 201, created.text
        case_id = created.json()["id"]
        uploaded = author.post(
            f"/api/cases/{case_id}/attachments",
            data={
                "expected_version": "1",
                "image_source_ref": "test",
                "image_source_note": "Second generated fixture",
            },
            files=[("images", ("second.png", png("blue"), "image/png"))],
        )
        assert uploaded.status_code == 201, uploaded.text
        with app.state.session_factory() as db:
            before_audits = db.scalar(select(func.count()).select_from(ActivityLog))
        damage_image(app, configured, case_id, damage, index=image_index)
        response = reviewer.post(
            f"/api/cases/{case_id}/reviews", json={**REVIEW_BODY, "expected_version": 2}
        )
        assert response.status_code == 422, response.text
        assert response.json()["error"]["code"] == "NOT_READY"
        assert (
            response.json()["error"]["request_id"] == response.headers["x-request-id"]
        )
        detail = author.get(f"/api/cases/{case_id}").json()
        assert detail["status"] == "open" and detail["row_version"] == 2
        assert detail["first_decided_at"] is None and detail["latest_decision"] is None
        assert detail["permissions"]["can_edit"]
        with app.state.session_factory() as db:
            assert count(db, ReviewEvent, case_id) == 0
            assert count(db, DecisionRevision, case_id) == 0
            assert (
                db.scalar(select(func.count()).select_from(ActivityLog))
                == before_audits
            )


@pytest.mark.parametrize("damage", ["missing", "hash_mismatch"])
def test_resubmit_checks_sources_and_still_allows_rejection(settings, damage):
    with authenticated_clients(settings) as (app, configured, author, reviewer):
        case_id = create(author).json()["id"]
        requested = reviewer.post(
            f"/api/cases/{case_id}/reviews",
            json={
                "expected_version": 1,
                "action": "request_info",
                "reason": "Cần bổ sung thông tin",
            },
        )
        assert requested.status_code == 201, requested.text
        damage_image(app, configured, case_id, damage)
        response = author.post(
            f"/api/cases/{case_id}/resubmit", json={"expected_version": 2}
        )
        assert (
            response.status_code == 422
            and response.json()["error"]["code"] == "NOT_READY"
        )
        detail = author.get(f"/api/cases/{case_id}").json()
        assert detail["status"] == "needs_info" and detail["row_version"] == 2
        with app.state.session_factory() as db:
            assert count(db, ReviewEvent, case_id) == 1
            assert (
                db.scalar(
                    select(func.count())
                    .select_from(ActivityLog)
                    .where(ActivityLog.action == "case_resubmitted")
                )
                == 0
            )
        rejected = reviewer.post(
            f"/api/cases/{case_id}/reviews",
            json={
                "expected_version": 2,
                "action": "reject",
                "reason": "Không thể phục hồi nguồn ảnh",
            },
        )
        assert (
            rejected.status_code == 201 and rejected.json()["case_status"] == "rejected"
        )


@pytest.mark.parametrize("damage", ["missing", "hash_mismatch"])
def test_revision_update_rejects_bad_source_without_changing_r1(settings, damage):
    with authenticated_clients(settings) as (app, configured, author, reviewer):
        case_id = create(author).json()["id"]
        approved = reviewer.post(f"/api/cases/{case_id}/reviews", json=REVIEW_BODY)
        assert approved.status_code == 201, approved.text
        revision = approved.json()["decision_revision"]
        before = author.get(f"/api/cases/{case_id}").json()
        damage_image(app, configured, case_id, damage)
        response = reviewer.post(
            f"/api/cases/{case_id}/reviews",
            json={
                **REVIEW_BODY,
                "expected_version": 2,
                "supersedes_revision_id": revision["id"],
                "change_reason": "Cập nhật quy tắc",
                "decision_text": "Quyết định r2",
            },
        )
        assert (
            response.status_code == 422
            and response.json()["error"]["code"] == "NOT_READY"
        )
        after = author.get(f"/api/cases/{case_id}").json()
        assert after == before
        with app.state.session_factory() as db:
            assert (
                count(db, ReviewEvent, case_id) == 1
                and count(db, DecisionRevision, case_id) == 1
            )


@pytest.mark.parametrize("format_", ["markdown", "pdf"])
def test_export_uses_app_cvat_allowlist_even_when_environment_differs(
    settings, monkeypatch, format_
):
    monkeypatch.setenv("CVAT_ALLOWED_HOSTS", "unrelated.example")
    settings = replace(settings, cvat_allowed_hosts=("cvat.team.example",))
    with authenticated_clients(settings) as (_, configured, author, reviewer):
        created = create(
            author, cvat_url="https://cvat.team.example/tasks/7/jobs/12?frame=24"
        )
        assert created.status_code == 201, created.text
        case_id = created.json()["id"]
        approved = reviewer.post(f"/api/cases/{case_id}/reviews", json=REVIEW_BODY)
        assert approved.status_code == 201, approved.text
        published = publish(
            reviewer, new_draft(reviewer, approved.json()["decision_revision"]["id"])
        )
        assert published.status_code == 200, published.text
        response = author.get(
            f"/api/guideline-releases/{published.json()['id']}/export?format={format_}"
        )
        assert response.status_code == 200, response.text
        if format_ == "markdown":
            assert configured.cvat_allowed_hosts[0] in response.text
        else:
            assert response.content.startswith(b"%PDF")
