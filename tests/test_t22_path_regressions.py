"""Windows path syntax is rejected on every OS, before restore writes."""

import json

import pytest
from test_backup_restore import BackupWorkspace

from backend.services.backup_service import (
    ERR_MANIFEST_INVALID,
    BackupError,
    _contained_path,
    restore_backup,
    verify_backup,
)


@pytest.fixture
def backup_workspace():
    workspace = BackupWorkspace()
    try:
        workspace.backup()
        yield workspace
    finally:
        workspace.close()


BAD_PATHS = [
    "D:/outside.png",
    r"D:\outside.png",
    "D:outside.db",
    "images/D:outside.png",
    r"images\D:\outside.png",
    "images/file.png:stream",
    r"\\server\share\file.png",
    r"\\?\C:\outside.png",
    "../outside.png",
    "/outside.png",
]


@pytest.mark.parametrize("bad_path", BAD_PATHS)
@pytest.mark.parametrize("entry_kind", ["database", "image"])
def test_manifest_path_rejected_before_target_creation(
    backup_workspace, bad_path, entry_kind
):
    w = backup_workspace
    backup = w.backups / "b1"
    manifest_path = backup / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    entry = manifest["database"] if entry_kind == "database" else manifest["images"][0]
    entry["path"] = bad_path
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    target = w.root / "restore-blocked"
    for action in (
        lambda: verify_backup(backup),
        lambda: restore_backup(backup, target),
    ):
        with pytest.raises(BackupError) as error:
            action()
        assert error.value.code == ERR_MANIFEST_INVALID
    assert not target.exists()


@pytest.mark.parametrize(
    "name", ["D:outside.db", "D:/outside", r"D:\outside", "images:stream"]
)
@pytest.mark.parametrize("argument", ["db_name", "images_name"])
def test_restore_names_rejected_before_writing(backup_workspace, name, argument):
    w = backup_workspace
    target = w.root / "blocked"
    with pytest.raises(BackupError) as error:
        restore_backup(w.backups / "b1", target, **{argument: name})
    assert error.value.code == ERR_MANIFEST_INVALID
    assert not target.exists()


def test_nested_relative_images_and_custom_names_still_restore(backup_workspace):
    w = backup_workspace
    result = restore_backup(
        w.backups / "b1", w.root / "restored", db_name="demo.db", images_name="pictures"
    )
    assert result["database"].is_file()
    assert (result["images_dir"] / "sub/case-02.png").read_bytes() == b"png-two"


def test_containment_rejects_symlink_before_file_access(tmp_path):
    root, outside = tmp_path / "root", tmp_path / "outside"
    root.mkdir()
    outside.mkdir()
    try:
        (root / "link").symlink_to(outside, target_is_directory=True)
    except OSError:
        pytest.skip("Symlink creation unavailable")
    with pytest.raises(BackupError) as error:
        _contained_path(root, "link/never-written.png")
    assert error.value.code == ERR_MANIFEST_INVALID
    assert not (outside / "never-written.png").exists()
