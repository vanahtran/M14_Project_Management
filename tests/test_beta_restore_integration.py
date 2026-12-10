"""Văn's T22 QA: exercise Tùng's unchanged CLIs on a real migrated app DB."""

import hashlib
import json
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

from fastapi.testclient import TestClient
from test_auth_integration import sign_in
from test_cases import create, png

from backend.app import create_app

pytest_plugins = ("test_auth_integration",)

ROOT = Path(__file__).resolve().parents[1]


def run_cli(script, *arguments, success=True):
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / script), *map(str, arguments)],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )
    if success:
        assert result.returncode == 0, result.stderr
    else:
        assert result.returncode != 0
    return result


def test_backup_restore_real_case_image_auth_and_schema(real_auth, tmp_path):
    app, settings = real_auth
    backup = tmp_path / "backup"
    target = tmp_path / "restored"
    with TestClient(app) as client:
        response = sign_in(client)
        client.headers["X-CSRF-Token"] = response.json()["csrf_token"]
        response = create(client)
        assert response.status_code == 201, response.text
        original = response.json()
        image_url = original["attachments"][0]["url"]
        original_image = client.get(image_url).content
        assert original_image == png()
        original_schema = client.get("/api/health").json()["schema_revision"]

        # Back up while the source app still has an open engine, using the CLI
        # rather than replacing Tùng's backup/restore implementation.
        database = app.state.engine.url.database
        report = json.loads(
            run_cli(
                "backup_data.py",
                "--db",
                database,
                "--images",
                settings.upload_dir,
                "--out",
                backup,
                "--json",
            ).stdout
        )
        assert report["manifest"]["counts"]["images"] == 1
        run_cli("backup_data.py", "--verify", backup)
        run_cli(
            "restore_data.py", "--backup", backup, "--target", target, "--check-only"
        )
        assert not target.exists()
        restored = json.loads(
            run_cli(
                "restore_data.py",
                "--backup",
                backup,
                "--target",
                target,
                "--json",
            ).stdout
        )

        restored_settings = replace(
            settings,
            database_url=f"sqlite:///{restored['database']}",
            upload_dir=Path(restored["images_dir"]),
        )
        restored_app = create_app(restored_settings)
        try:
            with TestClient(restored_app) as other:
                assert other.get(f"/api/cases/{original['id']}").status_code == 401
                sign_in(other)
                assert other.get(f"/api/cases/{original['id']}").json() == original
                restored_image = other.get(image_url).content
                assert (
                    hashlib.sha256(restored_image).digest()
                    == hashlib.sha256(original_image).digest()
                )
                assert (
                    other.get("/api/health").json()["schema_revision"]
                    == original_schema
                )
        finally:
            restored_app.state.engine.dispose()

        # No implicit overwrite of an existing target, no corrupt-image restore.
        run_cli(
            "restore_data.py", "--backup", backup, "--target", target, success=False
        )
        backup_image = next((backup / "images").rglob("*.png"))
        backup_image.write_bytes(b"corrupt-image")
        blocked_target = tmp_path / "blocked-restore"
        run_cli(
            "restore_data.py",
            "--backup",
            backup,
            "--target",
            blocked_target,
            success=False,
        )
        assert not blocked_target.exists()
