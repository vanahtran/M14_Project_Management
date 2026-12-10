"""Minh independent T22 review; temporary DBs and actual review/publish/auth."""

import hashlib
import json
import os
from dataclasses import replace
from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy import text
from test_beta_restore_integration import run_cli
from test_reuse_regressions import assert_counts, ready
from test_review_export_regressions import authenticated_clients
from test_t10_t18_integration import REVIEW_BODY, login, new_draft, publish

from backend.app import create_app


def test_restore_two_published_releases_snapshots_images_and_auth(settings, tmp_path):
    evidence = Path(os.environ.get("M14_T22_EVIDENCE_DIR", str(tmp_path)))
    with authenticated_clients(settings) as (app, configured, author, reviewer):
        case_id, v1, reuse_body = ready(author, reviewer)
        approved = reviewer.post(
            f"/api/cases/{case_id}/reviews",
            json={
                **REVIEW_BODY,
                "expected_version": 2,
                "supersedes_revision_id": reuse_body["revision_id"],
                "change_reason": "Independent restore review",
                "decision_text": "Quyết định bản hai",
            },
        )
        assert approved.status_code == 201, approved.text
        r2 = approved.json()["decision_revision"]["id"]
        v2_response = publish(
            reviewer, new_draft(reviewer, r2, version="v1.1", previous=v1["id"])
        )
        assert v2_response.status_code == 200, v2_response.text
        v2 = v2_response.json()
        reuse = author.post(
            "/api/reuse-events",
            json={
                **reuse_body,
                "release_item_id": v2["items"][0]["id"],
                "revision_id": r2,
            },
        )
        assert reuse.status_code == 201, reuse.text
        case = author.get(f"/api/cases/{case_id}").json()
        image_url = case["attachments"][0]["url"]
        image = author.get(image_url).content
        snapshots, markdown = {}, {}
        for release in (v1, v2):
            rid = release["id"]
            snapshots[rid] = reviewer.get(f"/api/guideline-releases/{rid}").json()
            md = reviewer.get(f"/api/guideline-releases/{rid}/export")
            assert md.status_code == 200, md.text
            markdown[rid] = md.content
        assert (
            snapshots[v1["id"]]["items"][0]["revision_id"]
            != snapshots[v2["id"]]["items"][0]["revision_id"]
        )
        with app.state.engine.connect() as conn:
            tables = [
                row[0]
                for row in conn.execute(
                    text(
                        "select name from sqlite_master where type='table' and name not like 'sqlite_%'"
                    )
                )
            ]
            before = {
                t: [
                    tuple(r)
                    for r in conn.execute(text(f'SELECT * FROM "{t}" ORDER BY rowid'))
                ]
                for t in tables
            }
        backup, target = tmp_path / "backup", tmp_path / "restored"
        run_cli(
            "backup_data.py",
            "--db",
            app.state.engine.url.database,
            "--images",
            configured.upload_dir,
            "--out",
            backup,
            "--json",
        )
        run_cli("backup_data.py", "--verify", backup)
        run_cli(
            "restore_data.py", "--backup", backup, "--target", target, "--check-only"
        )
        assert not target.exists()
        restored = json.loads(
            run_cli(
                "restore_data.py", "--backup", backup, "--target", target, "--json"
            ).stdout
        )
        restored_settings = replace(
            configured,
            database_url=f"sqlite:///{restored['database']}",
            upload_dir=Path(restored["images_dir"]),
        )
        other_app = create_app(restored_settings)
        try:
            with other_app.state.engine.connect() as conn:
                after = {
                    t: [
                        tuple(r)
                        for r in conn.execute(
                            text(f'SELECT * FROM "{t}" ORDER BY rowid')
                        )
                    ]
                    for t in tables
                }
                assert after == before
                assert conn.execute(text("PRAGMA integrity_check")).scalar() == "ok"
                assert conn.execute(text("PRAGMA foreign_key_check")).all() == []
            with TestClient(other_app) as a, TestClient(other_app) as r:
                assert a.get(image_url).status_code == 401
                login(a, "annotator")
                login(r, "reviewer")
                assert (
                    a.post(
                        f"/api/cases/{case_id}/reviews", json=REVIEW_BODY
                    ).status_code
                    == 403
                )
                assert a.get(f"/api/cases/{case_id}").json() == case
                assert a.get(image_url).content == image
                assert a.get("/api/health").json()["schema_revision"] == "0003_t20"
                for release in (v1, v2):
                    rid = release["id"]
                    assert (
                        r.get(f"/api/guideline-releases/{rid}").json() == snapshots[rid]
                    )
                    assert (
                        r.get(f"/api/guideline-releases/{rid}/export").content
                        == markdown[rid]
                    )
                    pdf = r.get(f"/api/guideline-releases/{rid}/export?format=pdf")
                    assert pdf.status_code == 200 and pdf.content.startswith(b"%PDF")
                retry = a.post(
                    "/api/reuse-events",
                    json={
                        **reuse_body,
                        "release_item_id": v2["items"][0]["id"],
                        "revision_id": r2,
                    },
                )
                assert (
                    retry.status_code == 200
                    and retry.json()["id"] == reuse.json()["id"]
                )
                assert_counts(other_app, 1)
                assert (
                    a.post(
                        "/api/auth/logout", headers={"X-CSRF-Token": "wrong"}
                    ).status_code
                    == 403
                )
                assert a.post("/api/auth/logout").status_code == 204
                assert a.get("/api/auth/me").status_code == 401
        finally:
            other_app.state.engine.dispose()
        evidence.joinpath("restore-result.json").write_text(
            json.dumps(
                {
                    "scenario": "T22 restore with two published releases",
                    "schema": "0003_t20",
                    "all_table_rows_equal_before_login": True,
                    "table_counts": {t: len(rows) for t, rows in before.items()},
                    "two_releases_and_revisions_preserved": True,
                    "release_details_equal": True,
                    "markdown_bytes_equal": True,
                    "pdf_exports_ok": True,
                    "image_sha256": hashlib.sha256(image).hexdigest(),
                    "image_bytes_equal": True,
                    "integrity_check": "ok",
                    "foreign_key_check": [],
                    "auth_roles_csrf_logout_ok": True,
                    "reuse_retry_deduplicated": True,
                },
                indent=2,
            ),
            encoding="utf-8",
        )
