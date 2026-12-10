"""Tests for T20 reuse events, impacted tasks, and metrics (TC08, TC09, TC10)."""

from __future__ import annotations

from fastapi.testclient import TestClient

from backend.models import (
    AnswerAttempt,
    DecisionRevision,
    EdgeCase,
    GuidelineRelease,
    Project,
    ReleaseItem,
    ReviewEvent,
    User,
)


def _seed_published_case(api):
    """Create a resolved case, r1, and published v1 release marked as current."""
    with api.state.session_factory() as db:
        case = EdgeCase(
            id=101,
            project_id=1,
            case_code="ADAS-101",
            title="Người đi bộ bị che khuất",
            question="Vẽ box như thế nào?",
            source_scene_key="scene-source-101",
            search_text="nguoi di bo bi che khuat",
            status="resolved",
            data_kind="operational",
            created_by=1,
            created_at="2026-12-01T08:00:00.000Z",
            first_decided_at="2026-12-01T08:01:00.000Z",
            first_usable_at="2026-12-01T08:02:00.000Z",
        )
        db.add(case)
        db.flush()
        review_ev = ReviewEvent(
            id=51,
            case_id=101,
            action="approve",
            reason="Đủ 20% cơ thể.",
            from_status="open",
            to_status="resolved",
            actor_id=2,
            created_at="2026-12-01T08:01:00.000Z",
        )
        db.add(review_ev)
        db.flush()
        rev = DecisionRevision(
            id=201,
            case_id=101,
            review_event_id=51,
            revision_no=1,
            decision_text="Vẽ box ôm phần nhìn thấy.",
            rationale="Đủ 20% cơ thể.",
            guideline_ref="R01",
            approved_by=2,
            approved_at="2026-12-01T08:01:00.000Z",
            case_snapshot={"schema_version": 1, "case": {"id": 101}},
        )
        db.add(rev)
        db.flush()
        rel = GuidelineRelease(
            id=301,
            project_id=1,
            version_label="v1",
            status="draft",
            change_reason="Initial release",
            guideline_markdown="# v1",
            created_by=2,
            creator_name="Reviewer",
            created_at="2026-12-01T08:01:30.000Z",
        )
        db.add(rel)
        db.flush()
        item = ReleaseItem(
            id=401,
            release_id=301,
            project_id=1,
            case_id=101,
            revision_id=201,
            snapshot_json={
                "schema_version": 1,
                "case": {"id": 101},
                "decision": {"id": 201},
            },
            search_text="nguoi di bo bi che khuat",
        )
        db.add(item)
        db.flush()
        rel.status = "published"
        rel.published_by = 2
        rel.publisher_name = "Reviewer"
        rel.published_at = "2026-12-01T08:02:00.000Z"
        proj = db.get(Project, 1)
        proj.current_release_id = 301
        db.commit()


def test_health_reports_t20_capabilities(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["schema_revision"] == "0003_t20"
    assert data["capabilities"]["reuse"] is True
    assert data["capabilities"]["metrics"] is True


def test_tc08_reuse_deduplication_and_validation(api, client):
    _seed_published_case(api)
    payload = {
        "release_item_id": 401,
        "revision_id": 201,
        "target_task_key": "cvat:demo/task:8/job:20/frame:35",
        "target_cvat_url": "https://app.cvat.ai/tasks/8/jobs/20?frame=35",
        "scene_key": "scene-target-002",
        "application_note": "Áp dụng quy tắc R01 cho tình huống mới.",
        "attempt_id": None,
    }

    r1 = client.post("/api/reuse-events", json=payload)
    assert r1.status_code == 201
    body1 = r1.json()
    assert body1["deduplicated"] is False
    assert body1["user_id"] == 1
    assert body1["data_kind"] == "operational"

    # Exact retry -> 200 deduplicated=True, same created_at
    r2 = client.post("/api/reuse-events", json=payload)
    assert r2.status_code == 200
    body2 = r2.json()
    assert body2["deduplicated"] is True
    assert body2["id"] == body1["id"]
    assert body2["created_at"] == body1["created_at"]

    # Same key with different metadata -> 409 DUPLICATE_CONFLICT
    bad_retry = {**payload, "application_note": "Sửa ghi chú khác"}
    r3 = client.post("/api/reuse-events", json=bad_retry)
    assert r3.status_code == 409
    assert r3.json()["error"]["code"] == "DUPLICATE_CONFLICT"

    # Same scene_key as source -> 422
    same_scene = {
        **payload,
        "target_task_key": "cvat:demo/task:8/job:20/frame:99",
        "scene_key": "scene-source-101",
    }
    r4 = client.post("/api/reuse-events", json=same_scene)
    assert r4.status_code == 422

    # Extra client-controlled user_id rejected -> 422
    r5 = client.post("/api/reuse-events", json={**payload, "user_id": 2})
    assert r5.status_code == 422

    # Unauthenticated -> 401
    with TestClient(api) as anon:
        assert anon.post("/api/reuse-events", json=payload).status_code == 401


def test_tc09_old_release_blocked_and_impacted_tasks(api, client):
    _seed_published_case(api)
    payload = {
        "release_item_id": 401,
        "revision_id": 201,
        "target_task_key": "cvat:demo/task:9/job:1/frame:10",
        "scene_key": "scene-target-010",
        "application_note": "Áp dụng trước khi phát hành v1.1.",
    }
    assert client.post("/api/reuse-events", json=payload).status_code == 201

    # Publish v1.1 so v1 (id=301) is no longer current
    with api.state.session_factory() as db:
        rel2 = GuidelineRelease(
            id=302,
            project_id=1,
            version_label="v1.1",
            status="published",
            change_reason="Update",
            guideline_markdown="# v1.1",
            supersedes_release_id=301,
            created_by=2,
            creator_name="Reviewer",
            created_at="2026-12-02T08:00:00.000Z",
            published_by=2,
            publisher_name="Reviewer",
            published_at="2026-12-02T08:01:00.000Z",
        )
        db.add(rel2)
        db.flush()
        proj = db.get(Project, 1)
        proj.current_release_id = 302
        db.commit()

    # Retry of already-recorded event on old release still returns 200
    retry = client.post("/api/reuse-events", json=payload)
    assert retry.status_code == 200
    assert retry.json()["deduplicated"] is True

    # New task targeting old release item -> 409 RELEASE_NOT_CURRENT
    new_task = {**payload, "target_task_key": "cvat:demo/task:9/job:1/frame:99"}
    blocked = client.post("/api/reuse-events", json=new_task)
    assert blocked.status_code == 409
    assert blocked.json()["error"]["code"] == "RELEASE_NOT_CURRENT"

    # Annotator cannot view impacted tasks -> 403
    assert client.get("/api/decision-revisions/201/impacted-tasks").status_code == 403

    # Reviewer sees impacted task
    with TestClient(
        api, headers={"test-user": "2", "X-CSRF-Token": "test-only-token"}
    ) as rev_client:
        res = rev_client.get("/api/decision-revisions/201/impacted-tasks")
        assert res.status_code == 200
        data = res.json()
        assert data["total"] == 1
        assert data["items"][0]["target_task_key"] == "cvat:demo/task:9/job:1/frame:10"
        assert data["items"][0]["users"] == [{"id": 1, "display_name": "Người tạo"}]
        assert res.status_code == 200
        assert (
            rev_client.get("/api/decision-revisions/9999/impacted-tasks").status_code
            == 404
        )


def test_tc10_metrics_operational_pilot_and_empty_state(api, client):
    # Annotator forbidden
    assert (
        client.get(
            "/api/metrics?project_id=1&from=2026-12-01T00:00:00Z&to=2026-12-21T00:00:00Z"
        ).status_code
        == 403
    )

    with TestClient(
        api, headers={"test-user": "2", "X-CSRF-Token": "test-only-token"}
    ) as rev_client:
        # Empty operational -> null means, 0 counts
        empty = rev_client.get(
            "/api/metrics?project_id=1&from=2026-12-01T00:00:00Z&to=2026-12-21T00:00:00Z&data_kind=operational"
        )
        assert empty.status_code == 200
        eb = empty.json()
        assert eb["operational"]["case_count"] == 0
        assert eb["operational"]["mean_decision_seconds"] is None
        assert eb["operational"]["mean_answer_seconds"] is None
        assert eb["reuse"]["event_count"] == 0

        # Seed operational case + reuse + 5 pilot attempts
        _seed_published_case(api)
        client.post(
            "/api/reuse-events",
            json={
                "release_item_id": 401,
                "revision_id": 201,
                "target_task_key": "cvat:demo/task:1/job:1/frame:1",
                "scene_key": "scene-op-1",
                "application_note": "Used in op.",
            },
        )

        op = rev_client.get(
            "/api/metrics?project_id=1&from=2026-12-01T00:00:00Z&to=2026-12-21T00:00:00Z&data_kind=operational"
        ).json()
        assert op["operational"]["case_count"] == 1
        assert op["operational"]["first_decision_count"] == 1
        assert op["operational"]["usable_count"] == 1
        assert op["operational"]["mean_decision_seconds"] == 60.0
        assert op["operational"]["mean_answer_seconds"] == 120.0
        assert op["reuse"]["event_count"] == 1
        assert op["reuse"]["distinct_source_case_count"] == 1
        assert op["reuse"]["distinct_target_task_count"] == 1

        with api.state.session_factory() as db:
            db.get(User, 1).participant_code = "P01"
            db.add_all(
                [
                    AnswerAttempt(
                        id=1,
                        project_id=1,
                        recorded_by=1,
                        participant_code="P01",
                        question_key="Q_BASE_01",
                        scene_key="s1",
                        phase="baseline",
                        method="static_guideline",
                        protocol_version="pilot-v0.1",
                        started_at="2026-12-10T08:00:00.000Z",
                        ended_at="2026-12-10T08:01:00.000Z",
                        elapsed_seconds=60.0,
                        timing_source="manual_stopwatch",
                        outcome="completed",
                        is_correct=True,
                        is_valid=True,
                        data_kind="pilot",
                    ),
                    AnswerAttempt(
                        id=2,
                        project_id=1,
                        recorded_by=1,
                        participant_code="P02",
                        question_key="Q_BASE_02",
                        scene_key="s2",
                        phase="baseline",
                        method="static_guideline",
                        protocol_version="pilot-v0.1",
                        started_at="2026-12-10T08:05:00.000Z",
                        ended_at="2026-12-10T08:06:20.000Z",
                        elapsed_seconds=80.0,
                        timing_source="manual_stopwatch",
                        outcome="completed",
                        is_correct=False,
                        is_valid=True,
                        data_kind="pilot",
                    ),
                    AnswerAttempt(
                        id=3,
                        project_id=1,
                        recorded_by=1,
                        participant_code="P01",
                        question_key="Q_PILOT_01",
                        scene_key="s3",
                        phase="pilot",
                        method="app",
                        protocol_version="pilot-v0.1",
                        started_at="2026-12-10T09:00:00.000Z",
                        ended_at="2026-12-10T09:00:30.000Z",
                        elapsed_seconds=30.0,
                        timing_source="manual_stopwatch",
                        outcome="completed",
                        is_correct=True,
                        is_valid=True,
                        data_kind="pilot",
                    ),
                    AnswerAttempt(
                        id=4,
                        project_id=1,
                        recorded_by=1,
                        participant_code="P02",
                        question_key="Q_PILOT_02",
                        scene_key="s4",
                        phase="pilot",
                        method="app",
                        protocol_version="pilot-v0.1",
                        started_at="2026-12-10T09:05:00.000Z",
                        ended_at="2026-12-10T09:05:40.000Z",
                        elapsed_seconds=40.0,
                        timing_source="manual_stopwatch",
                        outcome="completed",
                        is_correct=True,
                        is_valid=True,
                        data_kind="pilot",
                    ),
                    AnswerAttempt(
                        id=5,
                        project_id=1,
                        recorded_by=1,
                        participant_code="P03",
                        question_key="Q_PILOT_03",
                        scene_key="s5",
                        phase="pilot",
                        method="app",
                        protocol_version="pilot-v0.1",
                        started_at="2026-12-10T09:10:00.000Z",
                        ended_at="2026-12-10T09:10:35.000Z",
                        elapsed_seconds=35.0,
                        timing_source="manual_stopwatch",
                        outcome="completed",
                        is_correct=None,
                        is_valid=True,
                        data_kind="pilot",
                    ),
                ]
            )
            db.commit()

        # Link 1 pilot reuse event to attempt_id=3
        pr = client.post(
            "/api/reuse-events",
            json={
                "release_item_id": 401,
                "revision_id": 201,
                "target_task_key": "pilot-v0.1:P01:Q_PILOT_01",
                "scene_key": "s3",
                "application_note": "Pilot reuse",
                "attempt_id": 3,
            },
        )
        assert pr.status_code == 201
        assert pr.json()["data_kind"] == "pilot"

        pilot_metrics = rev_client.get(
            "/api/metrics?project_id=1&from=2026-12-01T00:00:00Z&to=2026-12-21T00:00:00Z&data_kind=pilot&protocol_version=pilot-v0.1"
        ).json()
        ev = pilot_metrics["evaluation"]
        assert ev["baseline"]["mean_seconds"] == 70.0
        assert ev["baseline"]["accuracy"] == 0.5
        assert ev["pilot"]["n_timed"] == 3
        assert ev["pilot"]["n_graded"] == 2
        assert ev["pilot"]["n_correct"] == 2
        assert ev["pilot"]["mean_seconds"] == 35.0
        assert ev["pilot"]["accuracy"] == 1.0
        assert ev["time_reduction_ratio"] == 0.5
        assert pilot_metrics["reuse"]["event_count"] == 1
