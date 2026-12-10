"""T17 integration tests on migrated SQLite and real image bytes.

approve_fixture inserts the T09/T10 handoff model; it is not a review/auth API.
"""

from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from threading import Barrier

import pytest
from alembic import command
from alembic.config import Config
from conftest import ROOT
from fastapi.testclient import TestClient
from sqlalchemy import func, inspect, select, text, update
from sqlalchemy.exc import IntegrityError
from test_cases import create

from backend.app import create_app
from backend.db import make_engine, session_factory, utc_now
from backend.models import (
    ActivityLog,
    Attachment,
    DecisionRevision,
    EdgeCase,
    GuidelineRelease,
    Project,
    ReviewEvent,
    User,
)
from backend.services.case_service import build_case_snapshot
from backend.services.export_service import render_release_markdown

REVIEWER = {"test-user": "2"}
PREFIX = "/api/guideline-releases"


def approve_fixture(
    api, case_id, *, decision="Vẽ box cho người bị che khuất", **snapshot_changes
):
    with api.state.session_factory() as db:
        case = db.get(EdgeCase, case_id)
        reviewer = db.get(User, 2)
        previous = db.scalar(
            select(DecisionRevision)
            .where(DecisionRevision.case_id == case_id)
            .order_by(DecisionRevision.revision_no.desc())
            .limit(1)
        )
        event = ReviewEvent(
            case_id=case_id,
            actor_id=2,
            action="approve",
            reason="Test approval",
            from_status=case.status,
            to_status="resolved",
        )
        db.add(event)
        db.flush()
        snapshot = build_case_snapshot(db, case, reviewer)
        snapshot.update(snapshot_changes)
        row = DecisionRevision(
            case_id=case_id,
            review_event_id=event.id,
            revision_no=previous.revision_no + 1 if previous else 1,
            decision_text=decision,
            rationale="Dựa trên vùng nhìn thấy",
            guideline_ref="R02",
            approved_by=2,
            approved_at=utc_now(),
            supersedes_revision_id=previous.id if previous else None,
            case_snapshot=snapshot,
        )
        db.add(row)
        case.status = "resolved"
        case.first_decided_at = case.first_decided_at or row.approved_at
        case.row_version += 1
        db.commit()
        return row.id


def draft(client, revisions, *, version="v1", project=1, previous=None, **changes):
    body = {
        "project_id": project,
        "version_label": version,
        "change_reason": "Phát hành guideline đã duyệt",
        "guideline_markdown": "# Quy tắc chung\nKiểm tra vùng nhìn thấy.",
        "supersedes_release_id": previous,
        "revision_ids": revisions,
    }
    body.update(changes)
    return client.post(PREFIX, json=body, headers=REVIEWER)


def publish(client, release, **changes):
    body = {
        "expected_version": release["row_version"],
        "expected_current_release_id": release["supersedes_release_id"],
        "acknowledged_removed_case_ids": [],
    }
    body.update(changes)
    return client.post(f"{PREFIX}/{release['id']}/publish", json=body, headers=REVIEWER)


def ready(client, api, **case_changes):
    case = create(client, **case_changes).json()
    revision = approve_fixture(api, case["id"])
    response = draft(client, [revision])
    assert response.status_code == 201, response.text
    return case, revision, response.json()


def error(response, status, code=None):
    assert response.status_code == status, response.text
    if code:
        assert response.json()["error"]["code"] == code, response.text


def test_publish_v1_r2_v11_and_immutable_old_export(client, api, settings):
    case, revision, release = ready(client, api)
    assert release["status"] == "draft" and not release["is_current"]
    assert client.get(f"/api/cases/{case['id']}").json()["effective_decision"] is None
    first = publish(client, release)
    assert first.status_code == 200, first.text
    first = first.json()
    assert (
        first["status"] == "published"
        and first["is_current"]
        and first["row_version"] == 2
    )
    assert (
        first["items"][0]["snapshot"]["case"]["creator"]["display_name"] == "Người tạo"
    )
    old_snapshot = deepcopy(first["items"])
    old_export = render_release_markdown(first).markdown
    detail = client.get(f"/api/cases/{case['id']}").json()
    first_usable = detail["first_usable_at"]
    assert first_usable and detail["latest_decision"]["publication_status"] == "current"
    assert detail["effective_decision"]["id"] == revision
    assert not detail["permissions"]["can_reuse"]  # Vũ's capability remains off
    assert (
        client.get("/api/projects").json()["items"][0]["current_release_id"]
        == first["id"]
    )
    second_revision = approve_fixture(api, case["id"], decision="Quyết định mới r2")
    interim = client.get(f"/api/cases/{case['id']}").json()
    assert interim["latest_decision"]["id"] == second_revision
    assert interim["latest_decision"]["publication_status"] == "unpublished"
    assert interim["effective_decision"]["id"] == revision
    second = draft(
        client, [second_revision], version="v1.1", previous=first["id"]
    ).json()
    second = publish(client, second)
    assert second.status_code == 200, second.text
    second = second.json()
    assert (
        second["is_current"]
        and second["items"][0]["snapshot"]["decision"]["supersedes_revision_id"]
        == revision
    )
    with api.state.session_factory() as db:
        db.get(User, 1).display_name = "Tên người tạo đã đổi"
        db.get(User, 2).display_name = "Tên reviewer đã đổi"
        db.get(Project, 1).name = "Project đã đổi"
        row = db.get(EdgeCase, case["id"])
        row.title = "Nội dung hiện tại đã đổi"
        row.tags = ["new"]
        row.data_kind = "pilot"
        db.commit()
    old = client.get(f"{PREFIX}/{first['id']}").json()
    assert not old["is_current"] and old["items"] == old_snapshot
    assert (
        old["published_by"] == first["published_by"]
        and old["created_by"] == first["created_by"]
    )
    assert render_release_markdown(old).markdown == old_export
    final = client.get(f"/api/cases/{case['id']}").json()
    assert (
        final["effective_decision"]["id"] == second_revision
        and final["first_usable_at"] == first_usable
    )
    # Reopen using the same DB/upload directory; no in-memory release store.
    restarted = create_app(
        settings,
        resolve_user_id=api.state.identity_resolver,
        require_csrf=api.state.mutation_guard,
    )
    with TestClient(restarted, headers={"test-user": "1"}) as other:
        assert other.get(f"{PREFIX}/{first['id']}").json() == old
    restarted.state.engine.dispose()


def test_permissions_lists_and_csrf(client, api):
    _case, _revision, release = ready(client, api)
    error(client.post(PREFIX, json={}), 403, "FORBIDDEN")
    error(client.get(f"{PREFIX}/{release['id']}"), 403, "FORBIDDEN")
    assert client.get(PREFIX).json()["items"] == []
    assert client.get(PREFIX, headers=REVIEWER).json()["total"] == 1
    error(
        client.post(
            f"{PREFIX}/{release['id']}/publish",
            headers={"test-user": "2", "X-CSRF-Token": "wrong"},
            json={"expected_version": 1, "expected_current_release_id": None},
        ),
        403,
        "CSRF_FAILED",
    )
    error(
        client.post(
            f"{PREFIX}/{release['id']}/publish",
            json={"expected_version": 1, "expected_current_release_id": None},
        ),
        403,
    )
    published = publish(client, release).json()
    assert client.get(PREFIX).json()["total"] == 1
    assert client.get(f"{PREFIX}/{release['id']}").json() == published
    for query in ("project_id=999",):
        error(client.get(PREFIX + "?" + query), 404)
    for query in ("page=1&page=2", "status=draft", "page_size=101", "page=0"):
        error(client.get(PREFIX + "?" + query), 422)
    assert client.get(PREFIX + "?page=100").json()["items"] == []
    app = create_app(api.state.settings)
    with TestClient(app) as unauthenticated:
        for path in (PREFIX, f"{PREFIX}/{release['id']}", "/api/cases?scope=effective"):
            error(unauthenticated.get(path), 401, "AUTH_REQUIRED")
        error(unauthenticated.post(PREFIX, json={}), 401)
    app.state.engine.dispose()


def test_draft_patch_cas_and_replace_all(client, api):
    _case, _r1, release = ready(client, api)
    other = create(client, title="Case thứ hai").json()
    r2 = approve_fixture(api, other["id"])
    response = client.patch(
        f"{PREFIX}/{release['id']}",
        headers=REVIEWER,
        json={
            "expected_version": 1,
            "revision_ids": [r2],
            "change_reason": "Chọn lại case",
        },
    )
    assert response.status_code == 200, response.text
    patched = response.json()
    assert patched["row_version"] == 2 and [
        item["case_id"] for item in patched["items"]
    ] == [other["id"]]
    error(
        client.patch(
            f"{PREFIX}/{release['id']}",
            headers=REVIEWER,
            json={"expected_version": 1, "change_reason": "Stale"},
        ),
        409,
        "VERSION_CONFLICT",
    )
    error(publish(client, release), 409, "VERSION_CONFLICT")
    published = publish(client, patched).json()
    error(
        client.patch(
            f"{PREFIX}/{release['id']}",
            headers=REVIEWER,
            json={
                "expected_version": published["row_version"],
                "change_reason": "Không được sửa",
            },
        ),
        409,
        "IMMUTABLE_RELEASE",
    )
    error(publish(client, published), 409, "IMMUTABLE_RELEASE")
    assert client.get(f"{PREFIX}/{release['id']}").json() == published


@pytest.mark.parametrize(
    "changes",
    [
        {"project_id": True},
        {"revision_ids": [True]},
        {"revision_ids": [1, 1]},
        {"version_label": " "},
        {"change_reason": " "},
        {"unknown": "x"},
    ],
)
def test_strict_create_input(client, changes):
    error(draft(client, [], **changes), 422)


@pytest.mark.parametrize(
    "changes",
    [
        {},
        {"revision_ids": None},
        {"guideline_markdown": None},
        {"change_reason": None},
        {"project_id": 2},
        {"version_label": "v2"},
        {"revision_ids": [1, 1]},
    ],
)
def test_strict_patch_input(client, api, changes):
    _, _, release = ready(client, api)
    error(
        client.patch(
            f"{PREFIX}/{release['id']}",
            headers=REVIEWER,
            json={"expected_version": 1, **changes},
        ),
        422,
    )


def test_invalid_revision_project_duplicate_case_and_label(client, api):
    case, r1, release = ready(client, api)
    r2 = approve_fixture(api, case["id"])
    error(draft(client, [r1, r2], version="v2"), 422, "INVALID_REVISION")
    error(
        draft(client, [r1], version="wrong-project", project=2), 422, "INVALID_REVISION"
    )
    error(draft(client, [9999], version="missing"), 422, "INVALID_REVISION")
    error(draft(client, [r1], version="missing-project", project=999), 404)
    error(draft(client, [r1]), 409, "DUPLICATE_CONFLICT")
    error(draft(client, [r1], version="bad-supersedes", previous=release["id"]), 422)
    error(client.get(PREFIX + "/999"), 404)
    # No partially-created draft survived validation or duplicate conflicts.
    assert client.get(PREFIX, headers=REVIEWER).json()["total"] == 1


def test_stale_revision_and_current_pointer_rollback(client, api):
    case, _r1, release = ready(client, api)
    r2 = approve_fixture(api, case["id"])
    error(publish(client, release), 409, "REVISION_NOT_LATEST")
    assert client.get(f"{PREFIX}/{release['id']}", headers=REVIEWER).json() == release
    patched = client.patch(
        f"{PREFIX}/{release['id']}",
        headers=REVIEWER,
        json={"expected_version": 1, "revision_ids": [r2]},
    ).json()
    first = publish(client, patched).json()
    stale = draft(client, [r2], version="v2").json()
    error(
        publish(client, stale, expected_current_release_id=first["id"]),
        409,
        "RELEASE_NOT_CURRENT",
    )
    current = draft(client, [r2], version="v3", previous=first["id"]).json()
    error(
        publish(client, current, expected_current_release_id=None),
        409,
        "RELEASE_NOT_CURRENT",
    )
    assert (
        client.get(f"{PREFIX}/{current['id']}", headers=REVIEWER).json()["row_version"]
        == 1
    )


@pytest.mark.parametrize("failure", ["missing", "corrupt", "audit"])
def test_publish_atomic_rollback(client, api, monkeypatch, failure):
    case, _, release = ready(client, api)
    with api.state.session_factory() as db:
        image = db.scalar(select(Attachment).where(Attachment.case_id == case["id"]))
        path = api.state.settings.upload_dir / image.storage_key
        before = db.scalar(select(func.count()).select_from(ActivityLog))
    if failure == "missing":
        path.unlink()
    elif failure == "corrupt":
        path.write_bytes(b"corrupt")
    else:
        from backend.services import release_service

        original = release_service._audit

        def fail_audit(db, release, user, action, request_id, **payload):
            if action == "release_published":
                raise OSError("Simulated storage failure")
            original(db, release, user, action, request_id, **payload)

        monkeypatch.setattr(release_service, "_audit", fail_audit)
    error(
        publish(client, release),
        503 if failure == "audit" else 409,
        "STORAGE_UNAVAILABLE" if failure == "audit" else "SNAPSHOT_SOURCE_MISSING",
    )
    assert client.get(f"{PREFIX}/{release['id']}", headers=REVIEWER).json() == release
    with api.state.session_factory() as db:
        assert db.get(Project, 1).current_release_id is None
        assert db.get(EdgeCase, case["id"]).first_usable_at is None
        assert db.scalar(select(func.count()).select_from(ActivityLog)) == before


def test_empty_release_and_guideline_fail_publish(client, api):
    empty = draft(client, [], guideline_markdown=" ").json()
    error(publish(client, empty), 422)
    case = create(client).json()
    r1 = approve_fixture(api, case["id"])
    nonempty = draft(client, [r1], version="v2", guideline_markdown=" ").json()
    error(publish(client, nonempty), 422)


def test_removal_acknowledgement_exact_set_and_carry_forward(client, api):
    case = create(client).json()
    other = create(client, title="Case thứ hai").json()
    r1, r2 = approve_fixture(api, case["id"]), approve_fixture(api, other["id"])
    first = publish(client, draft(client, [r1, r2]).json()).json()
    second = draft(client, [r1], version="v1.1", previous=first["id"]).json()
    for acknowledged in ([], [case["id"]], [case["id"], other["id"]]):
        response = publish(client, second, acknowledged_removed_case_ids=acknowledged)
        error(response, 409, "REMOVAL_ACK_REQUIRED")
        assert response.json()["error"]["fields"][0]["required_case_ids"] == [
            other["id"]
        ]
    error(
        publish(
            client, second, acknowledged_removed_case_ids=[other["id"], other["id"]]
        ),
        422,
    )
    final = publish(client, second, acknowledged_removed_case_ids=[other["id"]])
    assert final.status_code == 200, final.text
    assert client.get("/api/cases?scope=effective").json()["total"] == 1
    detail = client.get(f"/api/cases/{other['id']}").json()
    assert (
        detail["effective_decision"] is None
        and detail["latest_decision"]["publication_status"] == "historical"
    )
    assert (
        client.get(f"/api/cases?project_id=1&release_id={first['id']}").json()["total"]
        == 2
    )


def test_snapshot_filters_frozen_search_sort_pagination_and_hidden_notes(client, api):
    case = create(client, title="ĐƯỜNG 100%_x", tags=["pedestrian", "occlusion"]).json()
    r1 = approve_fixture(
        api,
        case["id"],
        decision="Quy tắc cũ",
        reference_notes={"secret": "Không được lộ"},
    )
    first = publish(client, draft(client, [r1]).json()).json()
    r2 = approve_fixture(api, case["id"], decision="Nội dung chưa phát hành")
    with api.state.session_factory() as db:
        row = db.get(EdgeCase, case["id"])
        row.title = "Nội dung mới"
        row.tags = ["new"]
        row.data_kind = "pilot"
        row.status = "needs_info"
        db.commit()
    for base in ("scope=effective", f"project_id=1&release_id={first['id']}"):
        response = client.get(
            "/api/cases?"
            + base
            + "&q=duong%20cu&tag=pedestrian&tag=occlusion&data_kind=operational&status=resolved"
        )
        assert response.status_code == 200, response.text
        result = response.json()
        assert result["total"] == 1 and result["items"][0]["title"] == "ĐƯỜNG 100%_x"
        assert result["items"][0]["latest_decision"]["id"] == r1
        assert result["items"][0]["selected_release_id"] == first["id"]
        assert "secret" not in str(result) and "reference_notes" not in str(result)
        for suffix in (
            "q=chua",
            "status=open",
            "tag=new",
            "data_kind=pilot",
            "category=other",
        ):
            assert client.get("/api/cases?" + base + "&" + suffix).json()["total"] == 0
        assert client.get("/api/cases?" + base + "&q=%25_x").json()["total"] == 1
        assert client.get("/api/cases?" + base + "&page=100").json()["items"] == []
    for query in (
        f"release_id={first['id']}",
        f"project_id=2&release_id={first['id']}",
        f"project_id=1&release_id={first['id']}&scope=effective",
    ):
        error(client.get("/api/cases?" + query), 422)
    error(client.get("/api/cases?project_id=1&release_id=999"), 404)
    draft_release = draft(client, [r2], version="v2", previous=first["id"]).json()
    error(
        client.get(f"/api/cases?project_id=1&release_id={draft_release['id']}"),
        409,
        "RELEASE_NOT_PUBLISHED",
    )
    assert client.get("/api/cases?scope=effective&project_id=2").json()["items"] == []


def test_concurrent_publish_single_winner(client, api):
    _, revision, first = ready(client, api)
    second = draft(client, [revision], version="v2").json()
    barrier = Barrier(2)

    def attempt(release):
        with TestClient(
            api, headers={"test-user": "2", "X-CSRF-Token": "test-only-token"}
        ) as own:
            barrier.wait(timeout=10)
            return publish(own, release)

    with ThreadPoolExecutor(max_workers=2) as pool:
        responses = list(pool.map(attempt, (first, second)))
    assert sorted(response.status_code for response in responses) == [200, 409]
    loser = next(response for response in responses if response.status_code == 409)
    assert loser.json()["error"]["code"] == "RELEASE_NOT_CURRENT"
    with api.state.session_factory() as db:
        assert (
            db.scalar(
                select(func.count())
                .select_from(GuidelineRelease)
                .where(GuidelineRelease.status == "published")
            )
            == 1
        )
        assert (
            db.scalar(
                select(func.count())
                .select_from(ActivityLog)
                .where(ActivityLog.action == "release_published")
            )
            == 1
        )


@pytest.mark.parametrize(
    "statement",
    [
        "UPDATE guideline_releases SET guideline_markdown='changed' WHERE id=:release",
        "DELETE FROM guideline_releases WHERE id=:release",
        "UPDATE release_items SET search_text='changed' WHERE release_id=:release",
        "DELETE FROM release_items WHERE release_id=:release",
        "UPDATE decision_revisions SET decision_text='changed' WHERE id=:revision",
        "DELETE FROM decision_revisions WHERE id=:revision",
        "UPDATE projects SET current_release_id=:release WHERE id=2",
    ],
)
def test_database_guards_published_immutability_and_project(client, api, statement):
    _, revision, release = ready(client, api)
    assert publish(client, release).status_code == 200
    with api.state.session_factory() as db, pytest.raises(IntegrityError):
        db.execute(text(statement), {"release": release["id"], "revision": revision})
        db.commit()


def test_draft_cannot_be_current_or_insert_into_published(client, api):
    _, _revision, release = ready(client, api)
    with api.state.session_factory() as db, pytest.raises(IntegrityError):
        db.execute(
            update(Project)
            .where(Project.id == 1)
            .values(current_release_id=release["id"])
        )
        db.commit()
    first = publish(client, release).json()
    second_case = create(client, title="Case mới").json()
    r2 = approve_fixture(api, second_case["id"])
    second = draft(client, [r2], version="v2", previous=first["id"]).json()
    for statement in (
        "UPDATE release_items SET release_id=:published WHERE release_id=:draft",
        (
            "INSERT INTO release_items(release_id,project_id,case_id,revision_id,snapshot_json,search_text) "
            "SELECT :published,project_id,case_id,revision_id,snapshot_json,search_text FROM release_items WHERE release_id=:draft"
        ),
    ):
        with api.state.session_factory() as db, pytest.raises(IntegrityError):
            db.execute(
                text(statement), {"published": first["id"], "draft": second["id"]}
            )
            db.commit()


def test_upgrade_populated_t09_preserves_rows_triggers_and_fk(settings):
    config = Config(str(ROOT / "alembic.ini"))
    config.attributes["database_url"] = settings.database_url
    command.upgrade(config, "0001_t09")
    engine = make_engine(settings.database_url)
    # Raw SQL: the old schema deliberately has no T17 column.
    with engine.begin() as conn:
        conn.execute(
            text(
                "INSERT INTO users(id,username,display_name,password_hash,role,created_at) VALUES (1,'test','Test','unused','annotator',:now)"
            ),
            {"now": utc_now()},
        )
        conn.execute(
            text(
                "INSERT INTO projects(id,name,description,is_active,created_at) VALUES (1,'Existing','',1,:now)"
            ),
            {"now": utc_now()},
        )
        conn.execute(
            text(
                "INSERT INTO edge_cases(id,case_code,project_id,created_by,title,description,question,tags,status,row_version,data_kind,source_scene_key,search_text,created_at,updated_at) "
                "VALUES(1,'EXISTING',1,1,'Existing','','Question','[]','open',1,'operational','test-scene','existing',:now,:now)"
            ),
            {"now": utc_now()},
        )
        conn.execute(
            text(
                "INSERT INTO activity_logs(actor_id,entity_type,entity_id,action,payload,created_at) VALUES(1,'edge_case',1,'created','{}',:now)"
            ),
            {"now": utc_now()},
        )
    command.upgrade(config, "head")
    command.check(config)
    with session_factory(engine)() as db:
        assert db.get(EdgeCase, 1).case_code == "EXISTING"
        assert db.get(Project, 1).current_release_id is None
        assert db.scalar(text("PRAGMA foreign_keys")) == 1
        assert db.execute(text("PRAGMA foreign_key_check")).all() == []
        assert db.scalar(select(func.count()).select_from(ActivityLog)) == 1
    with engine.begin() as conn, pytest.raises(IntegrityError):
        conn.execute(text("UPDATE activity_logs SET action='changed'"))
    assert "release_items" in inspect(engine).get_table_names()
    engine.dispose()


def test_downgrade_rejects_real_releases(client, api):
    ready(client, api)
    config = Config(str(ROOT / "alembic.ini"))
    config.attributes["database_url"] = api.state.settings.database_url
    with pytest.raises(RuntimeError, match="containing releases"):
        command.downgrade(config, "0001_t09")
    assert client.get(PREFIX, headers=REVIEWER).json()["total"] == 1


@pytest.mark.parametrize(
    "changes",
    [
        {"schema_version": 2},
        {"approved_by": {"id": 2}},
        {"attachments": []},
        {"attachments": [{"id": 1}]},
        {"tags": None},
    ],
)
def test_malformed_revision_snapshot_is_rejected(client, api, changes):
    case = create(client).json()
    revision = approve_fixture(api, case["id"], **changes)
    error(draft(client, [revision]), 409, "SNAPSHOT_INVALID")
    assert client.get(PREFIX, headers=REVIEWER).json()["total"] == 0


def test_unapproved_event_cannot_supply_release(client, api):
    case = create(client).json()
    with api.state.session_factory() as db:
        event = ReviewEvent(
            case_id=case["id"],
            actor_id=2,
            action="request_info",
            reason="Need details",
            from_status="open",
            to_status="needs_info",
        )
        db.add(event)
        db.flush()
        revision = DecisionRevision(
            case_id=case["id"],
            review_event_id=event.id,
            revision_no=1,
            decision_text="Cannot publish",
            rationale="Not approved",
            guideline_ref="R02",
            approved_by=2,
            case_snapshot=build_case_snapshot(
                db, db.get(EdgeCase, case["id"]), db.get(User, 2)
            ),
        )
        db.add(revision)
        db.commit()
        revision_id = revision.id
    error(draft(client, [revision_id]), 422, "INVALID_REVISION")


def test_effective_multiple_projects_and_stable_sort_pages(client, api):
    ids = [create(client, title=f"Case {i}").json()["id"] for i in range(3)]
    other = create(client, project_id=2).json()["id"]
    revisions = [approve_fixture(api, id_) for id_ in ids]
    other_revision = approve_fixture(api, other)
    first = publish(client, draft(client, revisions).json()).json()
    assert (
        publish(client, draft(client, [other_revision], project=2).json()).status_code
        == 200
    )
    results = client.get(
        "/api/cases?scope=effective&sort=created_at_asc&page_size=2"
    ).json()
    assert (
        results["total"] == 4 and [item["id"] for item in results["items"]] == ids[:2]
    )
    assert [
        item["id"]
        for item in client.get(
            "/api/cases?scope=effective&sort=created_at_asc&page_size=2&page=2"
        ).json()["items"]
    ] == [ids[2], other]
    assert client.get("/api/cases?scope=effective&project_id=1").json()["total"] == 3
    historical = client.get(
        f"/api/cases?project_id=1&release_id={first['id']}&sort=updated_at_desc"
    ).json()
    assert [item["id"] for item in historical["items"]] == list(reversed(ids))
    assert all(item["effective_decision"] is None for item in historical["items"])


def test_health_requires_t17_migration(settings):
    config = Config(str(ROOT / "alembic.ini"))
    config.attributes["database_url"] = settings.database_url
    command.upgrade(config, "0001_t09")
    app = create_app(settings)
    with TestClient(app) as client:
        error(client.get("/api/health"), 503, "SCHEMA_NOT_READY")
    app.state.engine.dispose()


def test_effective_response_keeps_selected_release_during_publish(
    client, api, monkeypatch
):
    from backend.services import release_service

    first_case = create(client).json()["id"]
    second_case = create(client, title="Case có thể bị bỏ").json()["id"]
    revisions = [approve_fixture(api, id_) for id_ in (first_case, second_case)]
    first = publish(client, draft(client, revisions).json()).json()
    second = draft(client, [revisions[0]], version="v2", previous=first["id"]).json()
    original = release_service.snapshot_case_dto
    advanced = False

    def advance_then_render(db, item, *, historical):
        nonlocal advanced
        if not advanced:
            advanced = True
            response = publish(
                client, second, acknowledged_removed_case_ids=[second_case]
            )
            assert response.status_code == 200, response.text
        return original(db, item, historical=historical)

    monkeypatch.setattr(release_service, "snapshot_case_dto", advance_then_render)
    result = client.get("/api/cases?scope=effective").json()
    assert result["total"] == 2 and len(result["items"]) == 2
    for item in result["items"]:
        assert item["selected_release_id"] == first["id"]
        assert item["effective_decision"]["release_id"] == first["id"]
        assert item["effective_decision"]["id"] == item["latest_decision"]["id"]
    assert client.get("/api/cases?scope=effective").json()["total"] == 1
