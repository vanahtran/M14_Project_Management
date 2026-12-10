"""PR #15 regressions using real SQLite, cookie/CSRF and review/publish routes."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from threading import Barrier

import pytest
import test_t10_t18_integration
from alembic import command
from alembic.config import Config
from conftest import ROOT
from fastapi.testclient import TestClient
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session
from test_cases import create
from test_review_export_regressions import authenticated_clients
from test_t10_t18_integration import REVIEW_BODY, new_draft, publish

from backend.models import ActivityLog, AnswerAttempt, EdgeCase, ReuseEvent, User
from backend.services import reuse_service


def ready(author, reviewer, *, data_kind="operational", app=None):
    created = create(author)
    assert created.status_code == 201, created.text
    case_id = created.json()["id"]
    if data_kind == "demo":
        # Like the seed importer, only a trusted server operation assigns demo.
        # Public create metadata deliberately cannot control the cohort.
        with app.state.session_factory() as db:
            db.get(EdgeCase, case_id).data_kind = "demo"
            db.commit()
    approved = reviewer.post(f"/api/cases/{case_id}/reviews", json=REVIEW_BODY)
    assert approved.status_code == 201, approved.text
    revision_id = approved.json()["decision_revision"]["id"]
    released = publish(reviewer, new_draft(reviewer, revision_id))
    assert released.status_code == 200, released.text
    release = released.json()
    return (
        case_id,
        release,
        {
            "release_item_id": release["items"][0]["id"],
            "revision_id": revision_id,
            "target_task_key": "manual:regression",
            "scene_key": "scene-target-regression",
            "application_note": "Apply a published decision to a different scene.",
        },
    )


def add_attempt(app, *, participant="P01", mapping="P01", recorder=1, kind="pilot"):
    with app.state.session_factory() as db:
        db.get(User, 1).participant_code = mapping
        attempt = AnswerAttempt(
            project_id=1,
            recorded_by=recorder,
            participant_code=participant,
            question_key="question-regression",
            scene_key="scene-target-regression",
            phase="pilot",
            method="app",
            protocol_version="regression-v1",
            attempt_no=1,
            started_at="2026-12-01T09:00:00.000Z",
            ended_at="2026-12-01T09:00:20.000Z",
            elapsed_seconds=20,
            timing_source="manual_stopwatch",
            pause_seconds=0,
            outcome="completed",
            is_correct=True,
            is_valid=True,
            data_kind=kind,
        )
        db.add(attempt)
        db.commit()
        return attempt.id


def assert_counts(app, expected):
    with app.state.session_factory() as db:
        assert db.scalar(select(func.count()).select_from(ReuseEvent)) == expected
        assert (
            db.scalar(
                select(func.count())
                .select_from(ActivityLog)
                .where(ActivityLog.action == "reuse_recorded")
            )
            == expected
        )


def pilot_metrics(reviewer):
    response = reviewer.get(
        "/api/metrics",
        params={
            "project_id": 1,
            "from": "2026-12-01T00:00:00Z",
            "to": "2027-01-01T00:00:00Z",
            "data_kind": "pilot",
            "protocol_version": "regression-v1",
        },
    )
    assert response.status_code == 200, response.text
    return response.json()


@pytest.mark.parametrize(
    "participant,mapping", [("P02", "P01"), ("P01", None), ("P01", " ")]
)
def test_participant_must_match_authenticated_user(settings, participant, mapping):
    with authenticated_clients(settings) as (app, _, author, reviewer):
        _, _, body = ready(author, reviewer)
        attempt_id = add_attempt(app, participant=participant, mapping=mapping)
        response = author.post(
            "/api/reuse-events", json={**body, "attempt_id": attempt_id}
        )
        assert response.status_code == 422, response.text
        assert response.json()["error"]["fields"][0]["field"] == "attempt_id"
        assert_counts(app, 0)


@pytest.mark.parametrize("source_kind", ["operational", "demo"])
def test_participant_can_use_attempt_recorded_by_reviewer(settings, source_kind):
    with authenticated_clients(settings) as (app, _, author, reviewer):
        case_id, release, body = ready(author, reviewer, data_kind=source_kind, app=app)
        attempt_id = add_attempt(app, recorder=2)
        response = author.post(
            "/api/reuse-events", json={**body, "attempt_id": attempt_id}
        )
        assert response.status_code == 201, response.text
        assert (
            response.json()["user_id"] == 1 and response.json()["data_kind"] == "pilot"
        )
        assert pilot_metrics(reviewer)["reuse"]["event_count"] == 1
        with app.state.session_factory() as db:
            assert db.get(AnswerAttempt, attempt_id).recorded_by == 2
            assert db.get(EdgeCase, case_id).data_kind == source_kind
        assert_counts(app, 1)
        # The integration keeps Tùng's release snapshot/export and auth intact.
        for extension in ("markdown", "pdf"):
            exported = reviewer.get(
                f"/api/guideline-releases/{release['id']}/export",
                params={"format": extension},
            )
            assert exported.status_code == 200, exported.text
        forbidden = author.get(
            "/api/metrics",
            params={"project_id": 1, "from": "2026-01-01", "to": "2027-01-01"},
        )
        assert forbidden.status_code == 403


def test_demo_attempt_cannot_create_pilot_reuse(settings):
    with authenticated_clients(settings) as (app, _, author, reviewer):
        _, _, body = ready(author, reviewer)
        attempt_id = add_attempt(app, kind="demo")
        response = author.post(
            "/api/reuse-events", json={**body, "attempt_id": attempt_id}
        )
        assert response.status_code == 422, response.text
        assert_counts(app, 0)
        metrics = pilot_metrics(reviewer)
        assert metrics["evaluation"]["pilot"]["n_total"] == 0
        assert metrics["reuse"]["event_count"] == 0


@pytest.mark.parametrize(
    "url",
    [
        "javascript:alert(1)",
        "https://forbidden.example/tasks/1/jobs/2?frame=3",
        "https://user:private-password@app.cvat.ai/tasks/1/jobs/2?frame=3",
        "https://app.cvat.ai/tasks/1/jobs/2",
    ],
)
def test_invalid_cvat_is_rejected_without_writing(settings, url):
    with authenticated_clients(settings) as (app, _, author, reviewer):
        _, _, body = ready(author, reviewer)
        response = author.post(
            "/api/reuse-events", json={**body, "target_cvat_url": url}
        )
        assert response.status_code == 422, response.text
        assert response.json()["error"]["fields"][0]["field"] == "target_cvat_url"
        assert "private-password" not in response.text
        assert_counts(app, 0)


def test_cvat_uses_settings_and_empty_allowlist_denies(settings, monkeypatch):
    with authenticated_clients(settings) as (app, configured, author, reviewer):
        _, _, body = ready(author, reviewer)
        monkeypatch.setenv("CVAT_ALLOWED_HOSTS", "unrelated.example")
        url = "https://custom.example/tasks/1/jobs/2?frame=3"
        app.state.settings = replace(configured, cvat_allowed_hosts=())
        response = author.post(
            "/api/reuse-events", json={**body, "target_cvat_url": url}
        )
        assert response.status_code == 422, response.text
        assert_counts(app, 0)
        app.state.settings = replace(configured, cvat_allowed_hosts=("custom.example",))
        response = author.post(
            "/api/reuse-events", json={**body, "target_cvat_url": url}
        )
        assert response.status_code == 201, response.text
        assert response.json()["target_cvat_url"] == url
        assert_counts(app, 1)


@pytest.mark.parametrize("conflicting", [False, True])
def test_concurrent_retry_keeps_one_event_and_audit(settings, monkeypatch, conflicting):
    with authenticated_clients(settings) as (app, _, author, reviewer):
        _, _, body = ready(author, reviewer)
        barrier = Barrier(2)
        original_scalar = Session.scalar

        def synchronize_lookup(db, statement, *args, **kwargs):
            result = original_scalar(db, statement, *args, **kwargs)
            columns = getattr(statement, "column_descriptions", [])
            if result is None and columns and columns[0].get("entity") is ReuseEvent:
                barrier.wait(timeout=10)
            return result

        monkeypatch.setattr(Session, "scalar", synchronize_lookup)

        def submit(index):
            with TestClient(
                app, cookies=dict(author.cookies), headers=dict(author.headers)
            ) as own:
                payload = dict(body)
                if conflicting and index:
                    payload["application_note"] = (
                        "A different note must not overwrite the winner."
                    )
                return own.post("/api/reuse-events", json=payload)

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(submit, range(2)))
        assert sorted(r.status_code for r in results) == (
            [201, 409] if conflicting else [200, 201]
        ), [r.text for r in results]
        winner = next(r.json() for r in results if r.status_code == 201)
        if conflicting:
            loser = next(r for r in results if r.status_code == 409)
            assert loser.json()["error"]["code"] == "DUPLICATE_CONFLICT"
        else:
            retry = next(r.json() for r in results if r.status_code == 200)
            assert retry["deduplicated"] is True
            assert (
                retry["id"] == winner["id"]
                and retry["created_at"] == winner["created_at"]
            )
        with app.state.session_factory() as db:
            assert (
                db.get(ReuseEvent, winner["id"]).application_note
                == winner["application_note"]
            )
        assert_counts(app, 1)


def test_retry_survives_new_release_but_new_reuse_of_old_release_is_blocked(settings):
    with authenticated_clients(settings) as (app, _, author, reviewer):
        _, release, body = ready(author, reviewer)
        created = author.post("/api/reuse-events", json=body)
        assert created.status_code == 201, created.text
        draft = new_draft(
            reviewer, body["revision_id"], version="v1.1", previous=release["id"]
        )
        assert publish(reviewer, draft).status_code == 200
        retry = author.post("/api/reuse-events", json=body)
        assert retry.status_code == 200 and retry.json()["deduplicated"] is True
        stale = author.post(
            "/api/reuse-events", json={**body, "target_task_key": "manual:new"}
        )
        assert (
            stale.status_code == 409
            and stale.json()["error"]["code"] == "RELEASE_NOT_CURRENT"
        )
        assert_counts(app, 1)


def test_publication_between_validation_and_insert_rolls_back(settings, monkeypatch):
    with authenticated_clients(settings) as (app, _, author, reviewer):
        _, release, body = ready(author, reviewer)
        draft = new_draft(
            reviewer, body["revision_id"], version="v1.1", previous=release["id"]
        )
        original_flush = Session.flush
        published = False

        def publish_before_insert(db, *args, **kwargs):
            nonlocal published
            if not published and any(isinstance(obj, ReuseEvent) for obj in db.new):
                published = True
                response = publish(reviewer, draft)
                assert response.status_code == 200, response.text
            return original_flush(db, *args, **kwargs)

        monkeypatch.setattr(Session, "flush", publish_before_insert)
        response = author.post("/api/reuse-events", json=body)
        assert published
        assert response.status_code == 409, response.text
        assert response.json()["error"]["code"] == "RELEASE_NOT_CURRENT"
        assert_counts(app, 0)


def test_audit_failure_rolls_back_event(settings, monkeypatch):
    with authenticated_clients(settings) as (app, _, author, reviewer):
        _, _, body = ready(author, reviewer)
        original_add = Session.add

        def fail_audit(db, instance, *args, **kwargs):
            if (
                isinstance(instance, ActivityLog)
                and instance.action == "reuse_recorded"
            ):
                raise OSError("Injected audit storage failure")
            return original_add(db, instance, *args, **kwargs)

        monkeypatch.setattr(Session, "add", fail_audit)
        response = author.post("/api/reuse-events", json=body)
        assert response.status_code == 503, response.text
        assert_counts(app, 0)


def test_upgrade_populated_t17_preserves_auth_review_and_exports(settings, monkeypatch):
    config = Config(str(ROOT / "alembic.ini"))
    config.attributes["database_url"] = settings.database_url

    def migrate_t17(_):
        command.upgrade(config, "0002_t17")

    monkeypatch.setattr(test_t10_t18_integration, "migrate", migrate_t17)
    with authenticated_clients(settings) as (app, _, author, reviewer):
        case_id, release, body = ready(author, reviewer)
        url = f"/api/guideline-releases/{release['id']}/export"
        before = reviewer.get(url)
        assert before.status_code == 200, before.text
        with app.state.session_factory() as db:
            audits = db.scalar(select(func.count()).select_from(ActivityLog))
        assert author.get("/api/health").status_code == 503
        app.state.engine.dispose()
        command.upgrade(config, "head")
        command.check(config)
        health = author.get("/api/health")
        assert health.status_code == 200, health.text
        assert health.json()["schema_revision"] == "0003_t20"
        assert author.get("/api/auth/me").status_code == 200
        detail = author.get(f"/api/cases/{case_id}").json()
        assert detail["status"] == "resolved" and detail["row_version"] == 2
        assert reviewer.get(url).content == before.content
        with app.state.session_factory() as db:
            assert db.scalar(select(func.count()).select_from(ActivityLog)) == audits
            assert db.execute(text("PRAGMA foreign_key_check")).all() == []
        response = author.post("/api/reuse-events", json=body)
        assert response.status_code == 201, response.text
        assert_counts(app, 1)


@pytest.mark.parametrize("conflicting", [False, True])
def test_retry_racing_winner_and_publication_compares_saved_event(
    settings, monkeypatch, conflicting
):
    with authenticated_clients(settings) as (app, _, author, reviewer):
        _, release, body = ready(author, reviewer)
        draft = new_draft(
            reviewer, body["revision_id"], version="v1.1", previous=release["id"]
        )
        original_lookup = reuse_service._find_existing
        raced = False
        winner = None

        def commit_winner_and_publish_after_empty_lookup(db, user_id, payload):
            nonlocal raced, winner
            existing = original_lookup(db, user_id, payload)
            if not raced and existing is None:
                raced = True
                response = author.post("/api/reuse-events", json=body)
                assert response.status_code == 201, response.text
                winner = response.json()
                published = publish(reviewer, draft)
                assert published.status_code == 200, published.text
            return existing

        monkeypatch.setattr(
            reuse_service,
            "_find_existing",
            commit_winner_and_publish_after_empty_lookup,
        )
        retry_body = dict(body)
        if conflicting:
            retry_body["application_note"] = (
                "Different metadata must not overwrite the winner."
            )
        response = author.post("/api/reuse-events", json=retry_body)
        assert raced and winner is not None
        if conflicting:
            assert response.status_code == 409, response.text
            assert response.json()["error"]["code"] == "DUPLICATE_CONFLICT"
        else:
            assert response.status_code == 200, response.text
            retry = response.json()
            assert retry["deduplicated"] is True
            assert retry["id"] == winner["id"]
            assert retry["created_at"] == winner["created_at"]
        assert_counts(app, 1)
        with app.state.session_factory() as db:
            assert (
                db.get(ReuseEvent, winner["id"]).application_note
                == body["application_note"]
            )
