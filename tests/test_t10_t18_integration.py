"""T10 review and T18 export end to end on the real T09/T17 app.

Cookie/session/CSRF come from ``install_auth``. Cases, review events, revisions,
releases and image bytes come from migrated SQLite and the real upload folder.
"""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from threading import Barrier
import json
import os
from pathlib import Path

from conftest import migrate
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from test_cases import create

from backend.app import create_app
from backend.manage_users import create_user
from backend.models import (
    ActivityLog,
    Attachment,
    DecisionRevision,
    EdgeCase,
    Project,
    ReviewEvent,
    User,
)
from backend.services.image_service import attachment_path

ORIGIN = "http://testserver"
PASSWORD = "t10-t18-integration-test-only"
REVIEWS = "/api/cases"
EXPORTS = "/api/guideline-releases"
REVIEW_BODY = {
    "expected_version": 1,
    "action": "approve",
    "reason": "Đủ ảnh và link CVAT để duyệt theo guideline.",
    "decision_text": "Vẽ bounding box cho đối tượng bị che khuất.",
    "guideline_ref": "R01",
    "supersedes_revision_id": None,
    "change_reason": None,
}


def login(client, username):
    response = client.post(
        "/api/auth/login", json={"username": username, "password": PASSWORD}
    )
    assert response.status_code == 200, response.text
    client.headers.update(
        {
            "X-CSRF-Token": response.json()["csrf_token"],
            "Origin": ORIGIN,
        }
    )


def new_draft(client, revision_id, *, version="v1", previous=None):
    response = client.post(
        EXPORTS,
        json={
            "project_id": 1,
            "version_label": version,
            "change_reason": "Kiểm tích hợp T10/T18",
            "guideline_markdown": "# Quy tắc\nẢnh và quyết định lấy từ snapshot.",
            "supersedes_release_id": previous,
            "revision_ids": [revision_id],
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def publish(client, draft):
    return client.post(
        f"{EXPORTS}/{draft['id']}/publish",
        json={
            "expected_version": draft["row_version"],
            "expected_current_release_id": draft["supersedes_release_id"],
            "acknowledged_removed_case_ids": [],
        },
    )


def build_app(settings, usernames):
    settings = replace(settings, app_origin=ORIGIN)
    migrate(settings)
    app = create_app(settings)
    with app.state.session_factory() as db:
        for username, role in usernames:
            create_user(
                db,
                username=username,
                display_name=username.title(),
                role=role,
                password=PASSWORD,
            )
        db.add(Project(id=1, name="T10/T18 integration"))
        db.commit()
    return app, settings


def test_review_history_resubmit_and_export_snapshot(settings):
    app, settings = build_app(
        settings, (("annotator", "annotator"), ("reviewer", "reviewer"))
    )
    try:
        with TestClient(app) as annotator, TestClient(app) as reviewer:
            login(annotator, "annotator")
            login(reviewer, "reviewer")

            created = create(annotator)
            assert created.status_code == 201, created.text
            case_id = created.json()["id"]
            with app.state.session_factory() as db:
                db.get(EdgeCase, case_id).reference_notes = {"gold": "secret"}
                db.commit()

            assert (
                annotator.post(
                    f"{REVIEWS}/{case_id}/reviews", json=REVIEW_BODY
                ).status_code
                == 403
            )
            no_csrf = reviewer.post(
                f"{REVIEWS}/{case_id}/reviews",
                headers={"X-CSRF-Token": ""},
                json=REVIEW_BODY,
            )
            assert no_csrf.status_code == 403
            assert no_csrf.json()["error"]["code"] == "CSRF_FAILED"
            response = reviewer.post(f"{REVIEWS}/{case_id}/reviews", json=REVIEW_BODY)
            assert response.status_code == 201, response.text
            approved = response.json()
            revision_one = approved["decision_revision"]
            assert approved["case_status"] == "resolved"
            assert approved["row_version"] == 2
            assert revision_one["revision_no"] == 1
            assert revision_one["publication_status"] == "unpublished"

            with app.state.session_factory() as db:
                case = db.get(EdgeCase, case_id)
                assert case.status == "resolved" and case.first_decided_at
                events = db.scalar(
                    select(func.count())
                    .select_from(ReviewEvent)
                    .where(ReviewEvent.case_id == case_id)
                )
                revisions = db.scalar(
                    select(func.count())
                    .select_from(DecisionRevision)
                    .where(DecisionRevision.case_id == case_id)
                )
                audit = db.scalar(
                    select(ActivityLog.action)
                    .where(
                        ActivityLog.entity_type == "edge_case",
                        ActivityLog.entity_id == case_id,
                    )
                    .order_by(ActivityLog.id.desc())
                )
                snapshot = db.get(DecisionRevision, revision_one["id"]).case_snapshot
                assert (events, revisions, audit) == (1, 1, "review_approved")
                assert snapshot["case_code"] == case.case_code
                assert snapshot["updated_at"] == case.updated_at
                assert snapshot["attachments"]
                assert snapshot["created_by"]["display_name"] == "Annotator"
                assert snapshot["approved_by"]["display_name"] == "Reviewer"

            history = annotator.get(f"{REVIEWS}/{case_id}/history")
            assert history.status_code == 200, history.text
            history_body = history.json()
            assert history_body["total"] == 1
            assert history_body["items"][0]["review"]["action"] == "approve"
            assert history_body["items"][0]["decision_revision"]["revision_no"] == 1
            assert "reference_notes" not in str(history_body)
            assert "gold" not in str(history_body)

            # An approved revision can be superseded by a new approval.
            update = {
                **REVIEW_BODY,
                "expected_version": 2,
                "reason": "Bổ sung quy tắc mới.",
                "supersedes_revision_id": revision_one["id"],
                "change_reason": "Mentor yêu cầu làm rõ quy tắc.",
            }
            response = reviewer.post(f"{REVIEWS}/{case_id}/reviews", json=update)
            assert response.status_code == 201, response.text
            revision_two = response.json()["decision_revision"]
            assert revision_two["revision_no"] == 2
            assert revision_two["supersedes_revision_id"] == revision_one["id"]
            history = annotator.get(
                f"{REVIEWS}/{case_id}/history?page=1&page_size=1"
            ).json()
            assert history["total"] == 2 and len(history["items"]) == 1
            assert history["items"][0]["decision_revision"]["revision_no"] == 2
            with app.state.session_factory() as db:
                actions = db.scalars(
                    select(ActivityLog.action)
                    .where(ActivityLog.entity_id == case_id)
                    .order_by(ActivityLog.id)
                ).all()
                assert actions[-1] == "review_approved"
                payload = db.scalar(
                    select(ActivityLog.payload)
                    .where(ActivityLog.action == "review_approved")
                    .order_by(ActivityLog.id.desc())
                )
                assert payload["change_reason"] == "Mentor yêu cầu làm rõ quy tắc."

            # request_info -> owner resubmit -> open, with non-owner/stale guards.
            second = create(
                annotator,
                title="Case cần bổ sung",
                question="Mô tả đã đủ chưa?",
            )
            assert second.status_code == 201, second.text
            second_id = second.json()["id"]
            request_info = reviewer.post(
                f"{REVIEWS}/{second_id}/reviews",
                json={
                    "expected_version": 1,
                    "action": "request_info",
                    "reason": "Thiếu mô tả vùng nhìn thấy.",
                },
            )
            assert request_info.status_code == 201, request_info.text
            assert request_info.json()["case_status"] == "needs_info"
            assert (
                reviewer.post(
                    f"{REVIEWS}/{second_id}/resubmit",
                    json={"expected_version": 2},
                ).status_code
                == 403
            )
            assert (
                annotator.post(
                    f"{REVIEWS}/{second_id}/resubmit",
                    json={"expected_version": 1},
                ).status_code
                == 409
            )
            resubmitted = annotator.post(
                f"{REVIEWS}/{second_id}/resubmit", json={"expected_version": 2}
            )
            assert resubmitted.status_code == 200, resubmitted.text
            assert resubmitted.json()["status"] == "open"
            assert resubmitted.json()["row_version"] == 3
            with app.state.session_factory() as db:
                assert (
                    db.scalar(
                        select(ActivityLog.action).where(
                            ActivityLog.entity_id == second_id,
                            ActivityLog.action == "case_resubmitted",
                        )
                    )
                    == "case_resubmitted"
                )
            assert (
                annotator.post(
                    f"{REVIEWS}/{second_id}/resubmit", json={"expected_version": 3}
                ).status_code
                == 409
            )
            assert (
                annotator.get(f"{REVIEWS}/{second_id}/history").json()["total"] == 1
            )

            # reject from open ends the flow without creating a revision.
            rejected = reviewer.post(
                f"{REVIEWS}/{second_id}/reviews",
                json={
                    "expected_version": 3,
                    "action": "reject",
                    "reason": "Thông tin vẫn chưa đủ để duyệt.",
                },
            )
            assert rejected.status_code == 201, rejected.text
            assert rejected.json()["case_status"] == "rejected"
            assert rejected.json()["decision_revision"] is None
            assert (
                annotator.post(
                    f"{REVIEWS}/{second_id}/resubmit",
                    json={"expected_version": 4},
                ).status_code
                == 409
            )
            rejected_history = annotator.get(
                f"{REVIEWS}/{second_id}/history"
            ).json()
            assert rejected_history["total"] == 2
            assert rejected_history["items"][0]["review"]["action"] == "reject"
            with app.state.session_factory() as db:
                assert (
                    db.scalar(
                        select(ActivityLog.action).where(
                            ActivityLog.entity_id == second_id,
                            ActivityLog.action == "review_rejected",
                        )
                    )
                    == "review_rejected"
                )

            # Draft export is rejected; published export uses the immutable snapshot.
            draft = new_draft(reviewer, revision_two["id"])
            assert (
                annotator.get(f"{EXPORTS}/{draft['id']}/export").json()["error"][
                    "code"
                ]
                == "RELEASE_NOT_PUBLISHED"
            )
            with TestClient(app) as anonymous:
                assert anonymous.get(f"{EXPORTS}/{draft['id']}/export").status_code == 401
            published = publish(reviewer, draft)
            assert published.status_code == 200, published.text
            release = published.json()

            markdown = annotator.get(f"{EXPORTS}/{release['id']}/export")
            assert markdown.status_code == 200, markdown.text
            assert markdown.headers["content-type"].startswith("text/markdown")
            assert "attachment;" in markdown.headers["content-disposition"]
            assert "Vẽ bounding box" in markdown.text
            assert "/api/attachments/" in markdown.text
            assert "gold" not in markdown.text and "secret" not in markdown.text
            first_markdown = markdown.text

            pdf = annotator.get(f"{EXPORTS}/{release['id']}/export?format=pdf")
            assert pdf.status_code == 200, pdf.text
            assert pdf.headers["content-type"] == "application/pdf"
            assert pdf.content.startswith(b"%PDF")
            assert b"/FontFile2" in pdf.content and b"/Subtype /Image" in pdf.content

            with app.state.session_factory() as db:
                db.get(EdgeCase, case_id).title = "Nội dung live đã đổi"
                db.get(User, 2).display_name = "Tên đã đổi"
                db.get(Project, 1).name = "Project đã đổi"
                db.commit()
            unchanged = annotator.get(f"{EXPORTS}/{release['id']}/export")
            assert unchanged.text == first_markdown

            with app.state.session_factory() as db:
                attachment = db.scalar(
                    select(Attachment).where(Attachment.case_id == case_id)
                )
                attachment_path(
                    settings.upload_dir, attachment.storage_key
                ).write_bytes(b"not an image")
            corrupted = annotator.get(f"{EXPORTS}/{release['id']}/export")
            assert corrupted.status_code == 409
            assert corrupted.json()["error"]["code"] == "SNAPSHOT_SOURCE_MISSING"

            bad_format = annotator.get(
                f"{EXPORTS}/{release['id']}/export?format=docx"
            )
            assert bad_format.status_code == 422
            assert (
                annotator.post(
                    f"{REVIEWS}/{case_id}/reviews",
                    json={**REVIEW_BODY, "expected_version": 3},
                ).status_code
                == 403  # creator is an annotator, never a reviewer
            )
    finally:
        app.state.engine.dispose()


def test_concurrent_reviews_only_one_revision(settings):
    app, _ = build_app(
        settings,
        (
            ("annotator", "annotator"),
            ("reviewer_one", "reviewer"),
            ("reviewer_two", "reviewer"),
        ),
    )
    try:
        with TestClient(app) as annotator, TestClient(
            app
        ) as reviewer_one, TestClient(app) as reviewer_two:
            login(annotator, "annotator")
            login(reviewer_one, "reviewer_one")
            login(reviewer_two, "reviewer_two")
            created = create(annotator)
            assert created.status_code == 201, created.text
            case_id = created.json()["id"]
            barrier = Barrier(2)

            def approve(client):
                barrier.wait(timeout=10)
                return client.post(
                    f"{REVIEWS}/{case_id}/reviews", json=REVIEW_BODY
                ).status_code

            with ThreadPoolExecutor(max_workers=2) as pool:
                results = sorted(
                    pool.map(approve, (reviewer_one, reviewer_two))
                )
            assert results == [201, 409], results
            with app.state.session_factory() as db:
                case = db.get(EdgeCase, case_id)
                assert case.status == "resolved" and case.row_version == 2
                assert (
                    db.scalar(
                        select(func.count())
                        .select_from(ReviewEvent)
                        .where(ReviewEvent.case_id == case_id)
                    )
                    == 1
                )
                assert (
                    db.scalar(
                        select(func.count())
                        .select_from(DecisionRevision)
                        .where(DecisionRevision.case_id == case_id)
                    )
                    == 1
                )
                evidence_dir = os.environ.get("M14_TC05_EVIDENCE_DIR")
                if evidence_dir:
                    Path(evidence_dir, "tc05-result.json").write_text(
                        json.dumps({"scenario": "two reviewers approve same version", "statuses": results,
                            "expected_version": 1, "row_version_after": case.row_version,
                            "case_status": case.status, "review_count": 1, "revision_count": 1,
                            "real_cookie_csrf_origin": True}, indent=2), encoding="utf-8"
                    )
    finally:
        app.state.engine.dispose()
