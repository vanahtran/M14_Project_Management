"""Automated technical rehearsal only: no human pilot measurements or gold."""

from test_reuse_regressions import add_attempt, assert_counts, pilot_metrics, ready
from test_review_export_regressions import authenticated_clients


def test_pilot_attempt_cannot_claim_reuse_for_another_scene(settings):
    with authenticated_clients(settings) as (app, _, author, reviewer):
        _, _, body = ready(author, reviewer)
        attempt_id = add_attempt(app, recorder=2)
        response = author.post(
            "/api/reuse-events",
            json={
                **body,
                "attempt_id": attempt_id,
                "scene_key": "unrelated-scene",
            },
        )
        assert response.status_code == 422, response.text
        assert_counts(app, 0)
        assert pilot_metrics(reviewer)["reuse"]["event_count"] == 0


def test_rehearsal_reuse_retry_conflict_and_permissions(settings):
    with authenticated_clients(settings) as (app, _, author, reviewer):
        _, _, body = ready(author, reviewer)
        attempt_id = add_attempt(app, recorder=2)
        body = {**body, "attempt_id": attempt_id}
        first = author.post("/api/reuse-events", json=body)
        assert first.status_code == 201, first.text
        retry = author.post("/api/reuse-events", json=body)
        assert retry.status_code == 200 and retry.json()["deduplicated"]
        assert first.json()["id"] == retry.json()["id"]
        conflict = author.post(
            "/api/reuse-events", json={**body, "application_note": "changed"}
        )
        assert conflict.status_code == 409
        assert conflict.json()["error"]["code"] == "DUPLICATE_CONFLICT"
        blocked = author.post(
            "/api/reuse-events",
            json={**body, "target_task_key": "manual:no-csrf"},
            headers={"X-CSRF-Token": "bad"},
        )
        assert blocked.status_code == 403
        metrics = pilot_metrics(reviewer)
        assert metrics["reuse"]["event_count"] == 1
        assert metrics["evaluation"]["pilot"]["n_total"] == 1
        assert_counts(app, 1)
