"""Seed importer on migrated SQLite, real image decoding and actual files."""

import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from dataclasses import replace
from pathlib import Path
from threading import Barrier

import pytest
from conftest import ROOT
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session
from test_cases import create, png

sys.path.insert(0, str(ROOT / "scripts"))
from seed_data import normalize_seed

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
from backend.services.image_service import FileBatch
from backend.services.seed_import_service import SeedImportError, import_seed_plan


@pytest.fixture
def source(tmp_path):
    root = tmp_path / "source"
    (root / "data" / "images").mkdir(parents=True)
    (root / "data" / "cases").mkdir()
    cases, sources = (
        [],
        [
            "| STT | File ảnh | Chủ đề | Tác giả | Giấy phép | Nguồn |",
            "|---|---|---|---|---|---|",
        ],
    )
    for i, color in enumerate(("red", "blue", "green"), 1):
        filename = f"adas_case_{i:02}.png"
        (root / "data" / "images" / filename).write_bytes(png(color))
        cases.append(
            {
                "case_id": f"ADAS-{i:03}",
                "project": "Seed demo",
                "created_by": "Vũ",
                "title": f"Case mẫu {i}",
                "question": "Có gán nhãn đối tượng không?",
                "tags": ["occlusion"],
                "image_path": f"data/images/{filename}",
                "cvat_link": f"TBD_PENDING_T07_JOB_{i}_FRAME_001",
                "reference_answer": "Đáp án tham chiếu chưa duyệt",
                "guideline_ref": "R01",
                "status": "draft_for_review",
            }
        )
        sources.append(
            f"| {i} | `{filename}` | Demo | Test author | CC BY 4.0 | [Link](https://commons.wikimedia.org/wiki/File:test_{i}.png) |"
        )
    (root / "data" / "SOURCES.md").write_text("\n".join(sources), encoding="utf-8")
    (root / "data" / "cases" / "seed_cases.json").write_text(
        json.dumps({"cases": cases}), encoding="utf-8"
    )
    return root


def plan(root):
    result = normalize_seed(root / "data" / "cases" / "seed_cases.json", root=root)
    assert result["errors"] == [], result
    return result


def run(api, root, *, apply=True, username="test_one", seed_plan=None):
    return import_seed_plan(
        api.state.settings,
        seed_plan if seed_plan is not None else plan(root),
        source_root=root,
        username=username,
        apply=apply,
    )


def total(db, model):
    return db.scalar(select(func.count()).select_from(model))


def image_files(settings):
    return sorted(path for path in settings.upload_dir.glob("*") if path.is_file())


def test_real_30_cases_idempotent_pending_and_no_auto_review(api, client, settings):
    first = run(api, ROOT)
    assert (
        first["inserted"] == 30
        and first["copied_images"] == 30
        and first["cvat_pending"] == 30
    )
    files = image_files(settings)
    with api.state.session_factory() as db:
        cases = db.scalars(select(EdgeCase).order_by(EdgeCase.case_code)).all()
        assert len(cases) == 30 and total(db, Attachment) == 30
        assert all(
            case.status == "open" and case.row_version == 1 and case.data_kind == "demo"
            for case in cases
        )
        assert all(
            case.cvat_url is None
            and case.first_decided_at is None
            and case.first_usable_at is None
            for case in cases
        )
        assert all(
            case.import_metadata["cvat_link_pending"] and case.reference_notes
            for case in cases
        )
        assert all(case.import_metadata["seed_import"]["fingerprint"] for case in cases)
        assert (
            total(db, ReviewEvent)
            == total(db, DecisionRevision)
            == total(db, GuidelineRelease)
            == 0
        )
        before = [
            (case.id, case.created_at, case.updated_at, case.import_metadata)
            for case in cases
        ]
        assert total(db, ActivityLog) == 30
    second = run(api, ROOT)
    assert (
        second["inserted"] == 0
        and second["unchanged"] == 30
        and second["copied_images"] == 0
    )
    assert image_files(settings) == files
    with api.state.session_factory() as db:
        cases = db.scalars(select(EdgeCase).order_by(EdgeCase.case_code)).all()
        assert before == [
            (case.id, case.created_at, case.updated_at, case.import_metadata)
            for case in cases
        ]
        assert total(db, ActivityLog) == 30
    listing = client.get("/api/cases?data_kind=demo&page_size=100").json()
    assert listing["total"] == 30
    case_id = listing["items"][0]["id"]
    public = client.get(f"/api/cases/{case_id}").json()
    assert (
        public["cvat_link_status"] == "pending_verification"
        and "reference_notes" not in public
    )
    assert client.get(public["attachments"][0]["url"]).status_code == 200


def test_preview_is_read_only(api, source, settings):
    before_db = Path(api.state.engine.url.database).read_bytes()
    result = run(api, source, apply=False)
    assert (
        result["mode"] == "dry_run"
        and result["would_insert"] == 3
        and result["inserted"] == 0
    )
    assert not settings.upload_dir.exists()
    assert Path(api.state.engine.url.database).read_bytes() == before_db
    with api.state.session_factory() as db:
        assert (
            total(db, EdgeCase) == total(db, Attachment) == total(db, ActivityLog) == 0
        )
        assert total(db, Project) == 2


@pytest.mark.parametrize(
    "metadata", [None, ["foreign metadata"], {"seed_import": "foreign format"}]
)
def test_foreign_case_code_conflict_aborts_before_first_copy(
    api, client, source, settings, metadata
):
    created = create(client).json()
    with api.state.session_factory() as db:
        db.get(EdgeCase, created["id"]).case_code = "ADAS-002"
        db.get(EdgeCase, created["id"]).import_metadata = metadata
        db.commit()
    files = image_files(settings)
    with pytest.raises(SeedImportError, match="không ghi đè") as error:
        run(api, source)
    assert error.value.code == "SEED_CONFLICT" and error.value.case_codes == [
        "ADAS-002"
    ]
    assert image_files(settings) == files
    with api.state.session_factory() as db:
        assert (
            total(db, EdgeCase) == total(db, Attachment) == total(db, ActivityLog) == 1
        )
        assert total(db, Project) == 2


def test_changed_source_or_owner_conflicts_without_overwriting(api, source, settings):
    seed = plan(source)
    run(api, source, seed_plan=seed)
    files = image_files(settings)
    changed = deepcopy(seed)
    changed["cases"][1]["title"] = "Nguồn đã đổi"
    for candidate, username in ((changed, "test_one"), (seed, "test_three")):
        with pytest.raises(SeedImportError) as error:
            run(api, source, seed_plan=candidate, username=username)
        assert error.value.code == "SEED_CONFLICT"
    assert image_files(settings) == files


def test_same_source_preserves_later_case_edits_and_real_review(api, client, source):
    seed = plan(source)
    seed["cases"][0]["cvat_url"] = "https://app.cvat.ai/tasks/7/jobs/12?frame=24"
    seed["cases"][0]["cvat_link_status"] = "provided"
    seed["cases"][0]["import_metadata"].pop("cvat_link_pending")
    result = run(api, source, seed_plan=seed)
    case_id = result["items"][0]["id"]
    patch = client.patch(
        f"/api/cases/{case_id}",
        json={"expected_version": 1, "title": "Tiêu đề đã sửa trên app"},
    )
    assert patch.status_code == 200, patch.text
    reviewed = client.post(
        f"/api/cases/{case_id}/reviews",
        headers={"test-user": "2"},
        json={
            "expected_version": 2,
            "action": "approve",
            "reason": "Kiểm theo guideline",
            "decision_text": "Quyết định được duyệt",
            "guideline_ref": "R01",
        },
    )
    assert reviewed.status_code == 201, reviewed.text
    before = client.get(f"/api/cases/{case_id}").json()
    assert run(api, source, seed_plan=seed)["unchanged"] == 3
    assert client.get(f"/api/cases/{case_id}").json() == before


@pytest.mark.parametrize("failure", ["copy", "commit"])
def test_failure_rolls_back_whole_batch_and_only_removes_new_files(
    api, client, source, settings, monkeypatch, failure
):
    existing = create(client).json()
    files = image_files(settings)
    original_bytes = [path.read_bytes() for path in files]
    if failure == "copy":
        original = FileBatch.save
        calls = 0

        def fail_copy(batch, image):
            nonlocal calls
            key = original(batch, image)
            calls += 1
            if calls == 2:
                raise OSError("Simulated copy failure after file creation")
            return key

        monkeypatch.setattr(FileBatch, "save", fail_copy)
    else:

        def fail_commit(db):
            raise OSError("Simulated commit failure")

        monkeypatch.setattr(Session, "commit", fail_commit)
    with pytest.raises(OSError):
        run(api, source)
    assert (
        image_files(settings) == files
        and [path.read_bytes() for path in files] == original_bytes
    )
    with api.state.session_factory() as db:
        assert (
            total(db, EdgeCase) == total(db, Attachment) == total(db, ActivityLog) == 1
        )
        assert total(db, Project) == 2
        assert db.get(EdgeCase, existing["id"]).title == existing["title"]


def test_two_importers_serialize_and_do_not_duplicate(api, source, settings):
    seed = plan(source)
    barrier = Barrier(2)

    def execute(_):
        barrier.wait(timeout=10)
        return run(api, source, seed_plan=seed)

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(execute, range(2)))
    assert sorted(result["inserted"] for result in results) == [0, 3]
    assert sorted(result["unchanged"] for result in results) == [0, 3]
    assert len(image_files(settings)) == 3
    with api.state.session_factory() as db:
        assert (
            total(db, EdgeCase) == total(db, Attachment) == total(db, ActivityLog) == 3
        )


@pytest.mark.parametrize(
    "state",
    [
        "unknown_user",
        "inactive",
        "missing_source",
        "changed_image",
        "invalid_image",
        "missing_attribution",
        "bad_plan",
    ],
)
def test_invalid_input_never_writes_partial_rows(api, source, settings, state):
    seed = plan(source)
    username = "test_one"
    if state == "unknown_user":
        username = "not_an_existing_account"
    elif state == "inactive":
        with api.state.session_factory() as db:
            db.get(User, 1).is_active = False
            db.commit()
    elif state == "missing_source":
        (source / seed["cases"][1]["attachments"][0]["path"]).unlink()
    elif state == "changed_image":
        (source / seed["cases"][1]["attachments"][0]["path"]).write_bytes(png("yellow"))
    elif state == "invalid_image":
        path = source / seed["cases"][1]["attachments"][0]["path"]
        path.write_bytes(path.read_bytes()[:24])
    elif state == "missing_attribution":
        (source / "data" / "SOURCES.md").unlink()
        seed = plan(source)
    else:
        seed["errors"] = [{"code": "invalid"}]
    with pytest.raises(SeedImportError):
        run(api, source, seed_plan=seed, username=username)
    assert image_files(settings) == []
    with api.state.session_factory() as db:
        assert (
            total(db, EdgeCase) == total(db, Attachment) == total(db, ActivityLog) == 0
        )
        assert total(db, Project) == 2


def test_rerun_reports_missing_uploaded_source_without_duplicate(api, source, settings):
    run(api, source)
    image_files(settings)[0].unlink()
    with pytest.raises(SeedImportError) as error:
        run(api, source)
    assert error.value.code == "IMPORTED_SOURCE_MISSING"
    assert len(image_files(settings)) == 2
    with api.state.session_factory() as db:
        assert total(db, EdgeCase) == total(db, Attachment) == 3


def test_cli_preview_apply_rerun_and_nonzero_error(api, source, settings):
    args = [
        sys.executable,
        "-X",
        "utf8",
        str(ROOT / "scripts" / "import_seed.py"),
        "--db",
        api.state.engine.url.database,
        "--images",
        str(settings.upload_dir),
        "--root",
        str(source),
        "--user",
        "test_one",
        "--json",
    ]
    for flags, count_ in (([], 0), (["--apply"], 3), (["--apply"], 0)):
        result = subprocess.run(
            args + flags, cwd=ROOT, capture_output=True, text=True, check=False
        )
        assert result.returncode == 0, result.stdout + result.stderr
        assert json.loads(result.stdout)["inserted"] == count_
    result = subprocess.run(
        args + ["--user", "missing", "--apply"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert (
        result.returncode == 1
        and json.loads(result.stdout)["error"]["code"] == "USER_NOT_READY"
    )


@pytest.mark.parametrize("apply", [False, True])
def test_inactive_project_preflight_rejects_preview_and_apply(
    api, source, settings, apply
):
    with api.state.session_factory() as db:
        db.add(Project(name="Seed demo", is_active=False))
        db.commit()
    with pytest.raises(SeedImportError) as error:
        run(api, source, apply=apply)
    assert error.value.code == "PROJECT_INACTIVE" and image_files(settings) == []
    with api.state.session_factory() as db:
        assert total(db, EdgeCase) == total(db, ActivityLog) == 0


@pytest.mark.parametrize("existing", [False, True])
def test_requires_existing_migrated_database(settings, source, tmp_path, existing):
    database = tmp_path / "unmigrated" / "seed.db"
    if existing:
        database.parent.mkdir()
        database.touch()
    configured = replace(settings, database_url=f"sqlite:///{database.as_posix()}")
    with pytest.raises(SeedImportError) as error:
        import_seed_plan(
            configured,
            plan(source),
            source_root=source,
            username="test_one",
            apply=True,
        )
    assert error.value.code == (
        "SCHEMA_NOT_READY" if existing else "DATABASE_NOT_FOUND"
    )
    assert not settings.upload_dir.exists()
    if not existing:
        assert not database.parent.exists()


def test_requires_nonempty_alembic_stamp(api, source, settings):
    with api.state.engine.begin() as connection:
        connection.execute(text("DELETE FROM alembic_version"))
    with pytest.raises(SeedImportError) as error:
        run(api, source)
    assert error.value.code == "SCHEMA_NOT_READY" and image_files(settings) == []
