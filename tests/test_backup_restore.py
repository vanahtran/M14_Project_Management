"""T22 pre-work - tests for SQLite + image backup/restore.

Không cần app FastAPI: test tạo SQLite tạm, ảnh tạm, chạy backup/verify/restore
và kiểm hash, migration, path traversal, ghi đè đích.
"""

import json
import sqlite3
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from backend.services.backup_service import (  # noqa: E402
    ERR_BACKUP_EXISTS,
    ERR_HASH_MISMATCH,
    ERR_IMAGES_NOT_FOUND,
    ERR_MANIFEST_INVALID,
    ERR_SIZE_MISMATCH,
    ERR_TARGET_NOT_EMPTY,
    BackupError,
    create_backup,
    restore_backup,
    verify_backup,
)
from backup_data import main as backup_main  # noqa: E402
from restore_data import main as restore_main  # noqa: E402


class BackupWorkspace:
    def __init__(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.db = self.root / "data" / "app.db"
        self.images = self.root / "data" / "uploads"
        self.backups = self.root / "backups"
        self.db.parent.mkdir(parents=True)
        self.images.mkdir(parents=True)
        self.create_database()
        (self.images / "case-01.jpg").write_bytes(b"jpeg-one")
        (self.images / "sub").mkdir()
        (self.images / "sub" / "case-02.png").write_bytes(b"png-two")

    def create_database(self) -> None:
        connection = sqlite3.connect(str(self.db))
        try:
            connection.execute("PRAGMA journal_mode=WAL")
            connection.execute(
                "CREATE TABLE cases (id INTEGER PRIMARY KEY, code TEXT NOT NULL)"
            )
            connection.execute(
                "CREATE TABLE alembic_version (version_num TEXT NOT NULL)"
            )
            connection.execute(
                "INSERT INTO alembic_version (version_num) VALUES ('0001_t09')"
            )
            connection.execute(
                "INSERT INTO cases (code) VALUES ('ADAS-001'), ('ADAS-002')"
            )
            connection.commit()
        finally:
            connection.close()

    def backup(self, name="b1", **kwargs):
        return create_backup(
            self.db, self.images, self.backups / name, **kwargs
        )

    def close(self) -> None:
        self.tmp.cleanup()


class BackupServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.workspace = BackupWorkspace()
        self.addCleanup(self.workspace.close)

    def assert_backup_error(self, code, func, *args, **kwargs):
        with self.assertRaises(BackupError) as ctx:
            func(*args, **kwargs)
        self.assertEqual(code, ctx.exception.code)
        self.assertTrue(ctx.exception.message)

    def test_backup_copies_database_and_images_with_manifest(self):
        report = self.workspace.backup()

        self.assertEqual(2, len(report.images))
        self.assertEqual("ok", report.manifest["database"]["integrity"])
        self.assertEqual(
            "0001_t09",
            report.manifest["database"]["migration"]["alembic_version"],
        )
        self.assertEqual(2, report.manifest["counts"]["images"])
        self.assertTrue((self.workspace.backups / "b1" / "manifest.json").exists())
        self.assertTrue(
            (self.workspace.backups / "b1" / "database.sqlite3").exists()
        )

        paths = sorted(entry.path for entry in report.images)
        self.assertEqual(
            ["images/case-01.jpg", "images/sub/case-02.png"], paths
        )

    def test_backup_is_consistent_with_uncheckpointed_wal(self):
        connection = sqlite3.connect(str(self.workspace.db))
        try:
            connection.execute("PRAGMA journal_mode=WAL")
            connection.execute("INSERT INTO cases (code) VALUES ('ADAS-003')")
            connection.commit()

            self.workspace.backup("wal")

            restored = self.workspace.root / "restored-wal"
            restore_backup(self.workspace.backups / "wal", restored)
        finally:
            connection.close()

        check = sqlite3.connect(str(restored / "app.db"))
        try:
            rows = check.execute("SELECT code FROM cases ORDER BY id").fetchall()
        finally:
            check.close()
        self.assertEqual(
            [("ADAS-001",), ("ADAS-002",), ("ADAS-003",)], rows
        )

    def test_verify_rejects_tampered_image(self):
        self.workspace.backup()
        target = self.workspace.backups / "b1" / "images" / "case-01.jpg"
        target.write_bytes(b"tampered")

        self.assert_backup_error(
            ERR_HASH_MISMATCH, verify_backup, self.workspace.backups / "b1"
        )

    def test_verify_rejects_tampered_size(self):
        self.workspace.backup()
        target = self.workspace.backups / "b1" / "images" / "case-01.jpg"
        target.write_bytes(b"x")

        self.assert_backup_error(
            ERR_SIZE_MISMATCH, verify_backup, self.workspace.backups / "b1"
        )

    def test_verify_rejects_tampered_database(self):
        self.workspace.backup()
        target = self.workspace.backups / "b1" / "database.sqlite3"
        target.write_bytes(b"not a database")

        self.assert_backup_error(
            ERR_SIZE_MISMATCH, verify_backup, self.workspace.backups / "b1"
        )

    def test_restore_returns_database_and_images(self):
        self.workspace.backup()
        target = self.workspace.root / "restored"

        report = restore_backup(self.workspace.backups / "b1", target)

        self.assertEqual(2, report["images"])
        self.assertTrue((target / "app.db").exists())
        self.assertEqual(
            b"jpeg-one", (target / "uploads" / "case-01.jpg").read_bytes()
        )
        self.assertEqual(
            b"png-two", (target / "uploads" / "sub" / "case-02.png").read_bytes()
        )

        connection = sqlite3.connect(str(target / "app.db"))
        try:
            rows = connection.execute(
                "SELECT code FROM cases ORDER BY id"
            ).fetchall()
            version = connection.execute(
                "SELECT version_num FROM alembic_version"
            ).fetchone()
        finally:
            connection.close()

        self.assertEqual([("ADAS-001",), ("ADAS-002",)], rows)
        self.assertEqual(("0001_t09",), version)

    def test_restore_refuses_non_empty_target_without_force(self):
        self.workspace.backup()
        target = self.workspace.root / "restored"
        target.mkdir()
        (target / "keep.txt").write_text("live data", encoding="utf-8")

        self.assert_backup_error(
            ERR_TARGET_NOT_EMPTY,
            restore_backup,
            self.workspace.backups / "b1",
            target,
        )
        self.assertTrue((target / "keep.txt").exists())

    def test_restore_force_replaces_target(self):
        self.workspace.backup()
        target = self.workspace.root / "restored"
        target.mkdir()
        (target / "old.txt").write_text("old", encoding="utf-8")

        restore_backup(self.workspace.backups / "b1", target, force=True)

        self.assertFalse((target / "old.txt").exists())
        self.assertTrue((target / "app.db").exists())

    def test_backup_refuses_to_overwrite_existing_backup(self):
        self.workspace.backup()
        self.assert_backup_error(
            ERR_BACKUP_EXISTS, self.workspace.backup
        )

    def test_empty_images_is_error_unless_allowed(self):
        for path in self.workspace.images.rglob("*"):
            if path.is_file():
                path.unlink()

        self.assert_backup_error(
            ERR_IMAGES_NOT_FOUND,
            create_backup,
            self.workspace.db,
            self.workspace.images,
            self.workspace.backups / "empty",
        )

        report = create_backup(
            self.workspace.db,
            self.workspace.images,
            self.workspace.backups / "empty",
            allow_empty_images=True,
        )
        self.assertEqual(0, len(report.images))

    def test_manifest_path_traversal_is_rejected(self):
        self.workspace.backup()
        manifest_path = self.workspace.backups / "b1" / "manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["images"][0]["path"] = "../escape.jpg"
        manifest_path.write_text(
            json.dumps(manifest), encoding="utf-8"
        )

        self.assert_backup_error(
            ERR_MANIFEST_INVALID,
            verify_backup,
            self.workspace.backups / "b1",
        )

    def test_manifest_counts_must_match_files(self):
        self.workspace.backup()
        manifest_path = self.workspace.backups / "b1" / "manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["counts"]["images"] = 99
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

        self.assert_backup_error(
            ERR_MANIFEST_INVALID,
            verify_backup,
            self.workspace.backups / "b1",
        )

    def test_restore_does_not_modify_backup(self):
        self.workspace.backup()
        manifest_path = self.workspace.backups / "b1" / "manifest.json"
        before = manifest_path.read_bytes()

        restore_backup(
            self.workspace.backups / "b1", self.workspace.root / "restored"
        )

        self.assertEqual(before, manifest_path.read_bytes())

    def test_cli_backup_verify_restore(self):
        backup_dir = self.workspace.backups / "cli"
        out = StringIO()
        with redirect_stdout(out):
            code = backup_main(
                [
                    "--db",
                    str(self.workspace.db),
                    "--images",
                    str(self.workspace.images),
                    "--out",
                    str(backup_dir),
                    "--json",
                ]
            )
        self.assertEqual(0, code)
        payload = json.loads(out.getvalue())
        self.assertEqual(2, payload["manifest"]["counts"]["images"])

        out = StringIO()
        with redirect_stdout(out):
            code = backup_main(["--verify", str(backup_dir), "--json"])
        self.assertEqual(0, code)
        self.assertEqual(2, len(json.loads(out.getvalue())["images"]))

        target = self.workspace.root / "cli-restored"
        out = StringIO()
        with redirect_stdout(out):
            code = restore_main(
                [
                    "--backup",
                    str(backup_dir),
                    "--target",
                    str(target),
                    "--json",
                ]
            )
        self.assertEqual(0, code)
        self.assertTrue((target / "app.db").exists())

    def test_cli_check_only_does_not_write_target(self):
        self.workspace.backup()
        target = self.workspace.root / "check-only"
        out = StringIO()
        with redirect_stdout(out):
            code = restore_main(
                [
                    "--backup",
                    str(self.workspace.backups / "b1"),
                    "--target",
                    str(target),
                    "--check-only",
                    "--json",
                ]
            )

        self.assertEqual(0, code)
        self.assertFalse(target.exists())
        self.assertEqual(2, json.loads(out.getvalue())["images"])

    def test_cli_errors_use_nonzero_exit(self):
        err = StringIO()
        with redirect_stderr(err):
            code = backup_main(
                [
                    "--db",
                    str(self.workspace.root / "missing.db"),
                    "--images",
                    str(self.workspace.images),
                    "--out",
                    str(self.workspace.backups / "missing"),
                ]
            )
        self.assertEqual(1, code)
        self.assertIn("DB_NOT_FOUND", err.getvalue())


if __name__ == "__main__":
    unittest.main()
