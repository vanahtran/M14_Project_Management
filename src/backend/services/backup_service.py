"""T22 - backup/restore SQLite + ảnh với manifest hash.

Dùng SQLite backup API thay vì copy file ``.db`` đang ghi. Mỗi backup gồm:

```
backup_dir/
  manifest.json
  database.sqlite3
  images/<đường dẫn tương đối giữ nguyên>
```

Manifest ghi hash/kích thước database, từng ảnh, migration version và thời
điểm tạo. Restore chỉ ghi vào thư mục đích sau khi verify toàn bộ hash; không
đụng database đang chạy nếu người vận hành không chỉ định đích khác.

Module thuần stdlib, không import FastAPI/SQLAlchemy.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import sqlite3
import tempfile
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Iterable, Mapping

MANIFEST_NAME = "manifest.json"
DATABASE_NAME = "database.sqlite3"
IMAGES_DIR_NAME = "images"
SCHEMA_VERSION = 1

ERR_DB_NOT_FOUND = "DB_NOT_FOUND"
ERR_IMAGES_NOT_FOUND = "IMAGES_NOT_FOUND"
ERR_BACKUP_EXISTS = "BACKUP_EXISTS"
ERR_BACKUP_INVALID = "BACKUP_INVALID"
ERR_MANIFEST_INVALID = "MANIFEST_INVALID"
ERR_HASH_MISMATCH = "HASH_MISMATCH"
ERR_SIZE_MISMATCH = "SIZE_MISMATCH"
ERR_TARGET_NOT_EMPTY = "TARGET_NOT_EMPTY"
ERR_RESTORE_FAILED = "RESTORE_FAILED"


class BackupError(Exception):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


@dataclass(frozen=True)
class FileEntry:
    path: str
    sha256: str
    size_bytes: int


@dataclass(frozen=True)
class BackupReport:
    backup_dir: Path
    manifest: Mapping
    database: FileEntry
    images: tuple[FileEntry, ...]


def _utc_now() -> str:
    return (
        datetime.now(timezone.utc)
        .isoformat(timespec="milliseconds")
        .replace("+00:00", "Z")
    )


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _safe_relative_posix(value: str) -> str:
    """Chuẩn hóa path tương đối, chặn absolute/`..`/ổ đĩa."""

    if not isinstance(value, str) or not value.strip():
        raise BackupError(ERR_MANIFEST_INVALID, "Manifest có path rỗng.")

    normalized = value.replace("\\", "/")
    pure = PurePosixPath(normalized)
    windows = PureWindowsPath(normalized)
    if (
        pure.is_absolute()
        or windows.drive
        or windows.root
        or any(part == ".." or ":" in part for part in pure.parts)
    ):
        raise BackupError(
            ERR_MANIFEST_INVALID,
            f"Manifest chứa path không an toàn: {value!r}",
        )
    if not pure.parts:
        raise BackupError(ERR_MANIFEST_INVALID, f"Manifest path rỗng: {value!r}")
    return str(pure)


def _contained_path(root: Path, relative: str) -> Path:
    """Validate both path syntaxes and prevent symlinks escaping the root."""
    relative = _safe_relative_posix(relative)
    resolved_root = root.resolve()
    candidate = (resolved_root / Path(*PurePosixPath(relative).parts)).resolve()
    if not candidate.is_relative_to(resolved_root):
        raise BackupError(ERR_MANIFEST_INVALID, "Đường dẫn vượt khỏi thư mục dữ liệu.")
    return candidate


def _migration_version(connection: sqlite3.Connection) -> dict:
    version: dict[str, object] = {"alembic_version": None, "user_version": None}

    try:
        row = connection.execute(
            "SELECT version_num FROM alembic_version LIMIT 1"
        ).fetchone()
        if row is not None:
            version["alembic_version"] = str(row[0])
    except sqlite3.DatabaseError:
        pass

    try:
        row = connection.execute("PRAGMA user_version").fetchone()
        if row is not None:
            version["user_version"] = int(row[0])
    except sqlite3.DatabaseError:
        pass

    return version


def _integrity_check(connection: sqlite3.Connection) -> str:
    row = connection.execute("PRAGMA integrity_check").fetchone()
    result = str(row[0]) if row else ""
    if result.lower() != "ok":
        raise BackupError(
            ERR_BACKUP_INVALID,
            f"SQLite integrity_check thất bại: {result}",
        )
    return result


def _copy_database(source: Path, target: Path) -> tuple[FileEntry, dict]:
    if not source.exists() or not source.is_file():
        raise BackupError(ERR_DB_NOT_FOUND, f"Không thấy database: {source}")

    try:
        source_conn = sqlite3.connect(str(source), timeout=30)
        try:
            _integrity_check(source_conn)
            migration = _migration_version(source_conn)
            target_conn = sqlite3.connect(str(target))
            try:
                source_conn.backup(target_conn)
                target_conn.commit()
                _integrity_check(target_conn)
            finally:
                target_conn.close()
        finally:
            source_conn.close()
    except sqlite3.DatabaseError as exc:
        raise BackupError(
            ERR_BACKUP_INVALID, f"Không backup được SQLite: {exc}"
        ) from exc

    entry = FileEntry(
        path=DATABASE_NAME,
        sha256=_sha256_file(target),
        size_bytes=target.stat().st_size,
    )
    if entry.size_bytes == 0:
        raise BackupError(ERR_BACKUP_INVALID, "Database backup rỗng.")
    return entry, migration


def _iter_image_files(images_dir: Path) -> Iterable[tuple[Path, str]]:
    if not images_dir.exists() or not images_dir.is_dir():
        raise BackupError(
            ERR_IMAGES_NOT_FOUND, f"Không thấy thư mục ảnh: {images_dir}"
        )

    for path in sorted(images_dir.rglob("*")):
        if path.is_dir():
            continue
        if not path.is_file():
            continue
        relative = path.relative_to(images_dir).as_posix()
        yield path, _safe_relative_posix(relative)


def _copy_images(images_dir: Path, target_images: Path) -> tuple[FileEntry, ...]:
    entries: list[FileEntry] = []
    target_images.mkdir(parents=True, exist_ok=True)

    for source, relative in _iter_image_files(images_dir):
        target = target_images / Path(*PurePosixPath(relative).parts)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        entry = FileEntry(
            path=f"{IMAGES_DIR_NAME}/{relative}",
            sha256=_sha256_file(target),
            size_bytes=target.stat().st_size,
        )
        entries.append(entry)

    return tuple(entries)


def _write_json_atomic(path: Path, payload: Mapping) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    handle = tempfile.NamedTemporaryFile(
        "w",
        encoding="utf-8",
        delete=False,
        dir=path.parent,
        prefix=f".{path.name}.",
        suffix=".tmp",
    )
    try:
        with handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2, sort_keys=True)
            handle.write("\n")
        os.replace(handle.name, path)
    except Exception:
        try:
            os.unlink(handle.name)
        except OSError:
            pass
        raise


def create_backup(
    db_path: Path,
    images_dir: Path,
    backup_dir: Path,
    *,
    now: str | None = None,
    allow_empty_images: bool = False,
) -> BackupReport:
    """Tạo backup mới; không ghi đè backup đã có."""

    db_path = Path(db_path).resolve()
    images_dir = Path(images_dir).resolve()
    backup_dir = Path(backup_dir).resolve()

    if backup_dir.exists() and any(backup_dir.iterdir()):
        raise BackupError(
            ERR_BACKUP_EXISTS,
            f"Thư mục backup đã có dữ liệu: {backup_dir}",
        )

    backup_dir.mkdir(parents=True, exist_ok=True)
    temp_dir = backup_dir.parent / f".{backup_dir.name}.tmp-{uuid.uuid4().hex}"
    temp_dir.mkdir(parents=True, exist_ok=False)

    try:
        database, migration = _copy_database(
            db_path, temp_dir / DATABASE_NAME
        )
        images = _copy_images(images_dir, temp_dir / IMAGES_DIR_NAME)
        if not images and not allow_empty_images:
            raise BackupError(
                ERR_IMAGES_NOT_FOUND,
                f"Thư mục ảnh rỗng: {images_dir}",
            )

        manifest = {
            "schema_version": SCHEMA_VERSION,
            "kind": "m14_data_backup",
            "created_at": now or _utc_now(),
            "database": {
                "path": database.path,
                "sha256": database.sha256,
                "size_bytes": database.size_bytes,
                "integrity": "ok",
                "migration": migration,
            },
            "images": [
                {
                    "path": entry.path,
                    "sha256": entry.sha256,
                    "size_bytes": entry.size_bytes,
                }
                for entry in images
            ],
            "counts": {
                "images": len(images),
                "image_bytes": sum(entry.size_bytes for entry in images),
            },
        }
        _write_json_atomic(temp_dir / MANIFEST_NAME, manifest)

        if backup_dir.exists():
            backup_dir.rmdir()
        os.replace(temp_dir, backup_dir)
    except Exception:
        shutil.rmtree(temp_dir, ignore_errors=True)
        raise

    report = verify_backup(backup_dir)
    return BackupReport(
        backup_dir=backup_dir,
        manifest=report["manifest"],
        database=database,
        images=images,
    )


def _load_manifest(backup_dir: Path) -> Mapping:
    manifest_path = backup_dir / MANIFEST_NAME
    if not manifest_path.exists():
        raise BackupError(
            ERR_MANIFEST_INVALID, f"Thiếu manifest: {manifest_path}"
        )

    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise BackupError(
            ERR_MANIFEST_INVALID, f"Manifest không đọc được: {exc}"
        ) from exc

    if not isinstance(manifest, Mapping):
        raise BackupError(ERR_MANIFEST_INVALID, "Manifest phải là object.")
    if manifest.get("schema_version") != SCHEMA_VERSION:
        raise BackupError(
            ERR_MANIFEST_INVALID,
            f"schema_version phải là {SCHEMA_VERSION}.",
        )
    if manifest.get("kind") != "m14_data_backup":
        raise BackupError(ERR_MANIFEST_INVALID, "Manifest không đúng loại.")
    return manifest


def _check_entry(
    root: Path,
    path_value: object,
    sha256_value: object,
    size_value: object,
    *,
    label: str,
) -> FileEntry:
    if not isinstance(path_value, str):
        raise BackupError(ERR_MANIFEST_INVALID, f"{label}: path phải là chuỗi.")
    relative = _safe_relative_posix(path_value)

    if not isinstance(sha256_value, str) or len(sha256_value) != 64:
        raise BackupError(
            ERR_MANIFEST_INVALID, f"{label}: sha256 không hợp lệ."
        )
    if (
        isinstance(size_value, bool)
        or not isinstance(size_value, int)
        or size_value < 0
    ):
        raise BackupError(
            ERR_MANIFEST_INVALID, f"{label}: size_bytes không hợp lệ."
        )

    path = _contained_path(root, relative)
    if not path.exists() or not path.is_file():
        raise BackupError(ERR_BACKUP_INVALID, f"{label}: thiếu file {relative}.")
    if path.stat().st_size != size_value:
        raise BackupError(
            ERR_SIZE_MISMATCH,
            f"{label}: kích thước {relative} không khớp manifest.",
        )
    if _sha256_file(path) != sha256_value.lower():
        raise BackupError(
            ERR_HASH_MISMATCH, f"{label}: hash {relative} không khớp manifest."
        )

    return FileEntry(
        path=relative,
        sha256=sha256_value.lower(),
        size_bytes=size_value,
    )


def verify_backup(backup_dir: Path) -> dict:
    """Kiểm manifest, database và toàn bộ ảnh; trả report hoặc raise."""

    backup_dir = Path(backup_dir).resolve()
    manifest = _load_manifest(backup_dir)

    database_raw = manifest.get("database")
    if not isinstance(database_raw, Mapping):
        raise BackupError(ERR_MANIFEST_INVALID, "Manifest thiếu database.")
    database = _check_entry(
        backup_dir,
        database_raw.get("path"),
        database_raw.get("sha256"),
        database_raw.get("size_bytes"),
        label="database",
    )

    database_path = backup_dir / Path(*PurePosixPath(database.path).parts)
    try:
        connection = sqlite3.connect(
            f"{database_path.as_uri()}?mode=ro",
            uri=True,
            timeout=30,
        )
    except sqlite3.DatabaseError as exc:
        raise BackupError(
            ERR_BACKUP_INVALID, f"Không mở được database backup: {exc}"
        ) from exc
    try:
        _integrity_check(connection)
        migration = _migration_version(connection)
    except sqlite3.DatabaseError as exc:
        raise BackupError(
            ERR_BACKUP_INVALID, f"Database backup hỏng: {exc}"
        ) from exc
    finally:
        connection.close()

    expected_migration = database_raw.get("migration")
    if isinstance(expected_migration, Mapping) and dict(expected_migration) != migration:
        raise BackupError(
            ERR_BACKUP_INVALID,
            "Migration version trong manifest không khớp database backup.",
        )

    images_raw = manifest.get("images")
    if not isinstance(images_raw, list):
        raise BackupError(ERR_MANIFEST_INVALID, "Manifest thiếu images.")
    images = tuple(
        _check_entry(
            backup_dir,
            entry.get("path"),
            entry.get("sha256"),
            entry.get("size_bytes"),
            label=f"images[{index}]",
        )
        for index, entry in enumerate(images_raw)
        if isinstance(entry, Mapping)
    )
    if len(images) != len(images_raw):
        raise BackupError(
            ERR_MANIFEST_INVALID, "Manifest có phần tử images không phải object."
        )

    counts = manifest.get("counts")
    if counts is not None:
        if not isinstance(counts, Mapping):
            raise BackupError(
                ERR_MANIFEST_INVALID, "Manifest counts phải là object."
            )
        if counts.get("images") != len(images):
            raise BackupError(
                ERR_MANIFEST_INVALID,
                "counts.images không khớp danh sách ảnh.",
            )
        total_bytes = sum(entry.size_bytes for entry in images)
        if counts.get("image_bytes") != total_bytes:
            raise BackupError(
                ERR_MANIFEST_INVALID,
                "counts.image_bytes không khớp manifest.",
            )

    return {
        "backup_dir": backup_dir,
        "manifest": manifest,
        "database": database,
        "images": images,
        "migration": migration,
    }


def _assert_target_ready(target_dir: Path, force: bool) -> None:
    if not target_dir.exists():
        return
    if not target_dir.is_dir():
        raise BackupError(
            ERR_TARGET_NOT_EMPTY, f"Đích không phải thư mục: {target_dir}"
        )
    if any(target_dir.iterdir()) and not force:
        raise BackupError(
            ERR_TARGET_NOT_EMPTY,
            f"Đích đã có dữ liệu; dùng --force sau khi kiểm: {target_dir}",
        )


def restore_backup(
    backup_dir: Path,
    target_dir: Path,
    *,
    force: bool = False,
    db_name: str = "app.db",
    images_name: str = "uploads",
) -> dict:
    """Restore vào thư mục đích sau khi verify; không sửa backup gốc."""

    backup_dir = Path(backup_dir).resolve()
    target_dir = Path(target_dir).resolve()
    if target_dir.is_relative_to(backup_dir) or backup_dir.is_relative_to(target_dir):
        raise BackupError(
            ERR_MANIFEST_INVALID,
            "Đích restore phải nằm ngoài backup và không được chứa thư mục backup.",
        )
    report = verify_backup(backup_dir)

    db_name = _safe_relative_posix(db_name)
    images_name = _safe_relative_posix(images_name)
    if "/" in db_name or "/" in images_name:
        raise BackupError(
            ERR_MANIFEST_INVALID,
            "db_name/images_name phải là tên file/thư mục đơn.",
        )

    _assert_target_ready(target_dir, force)
    target_dir.parent.mkdir(parents=True, exist_ok=True)

    temp_dir = target_dir.parent / f".{target_dir.name}.restore-{uuid.uuid4().hex}"
    temp_dir.mkdir(parents=True, exist_ok=False)
    old_dir = target_dir.parent / f".{target_dir.name}.old-{uuid.uuid4().hex}"

    try:
        shutil.copy2(
            _contained_path(backup_dir, report["database"].path),
            _contained_path(temp_dir, db_name),
        )

        restored_images = 0
        for entry in report["images"]:
            relative = PurePosixPath(entry.path)
            if relative.parts and relative.parts[0] == IMAGES_DIR_NAME:
                relative = PurePosixPath(*relative.parts[1:])
            destination = _contained_path(
                temp_dir, f"{images_name}/{relative.as_posix()}"
            )
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(
                _contained_path(backup_dir, entry.path), destination
            )
            if _sha256_file(destination) != entry.sha256:
                raise BackupError(
                    ERR_HASH_MISMATCH,
                    f"Hash ảnh sau restore không khớp: {entry.path}",
                )
            restored_images += 1

        restored_db = temp_dir / db_name
        if _sha256_file(restored_db) != report["database"].sha256:
            raise BackupError(
                ERR_HASH_MISMATCH, "Hash database sau restore không khớp."
            )

        connection = sqlite3.connect(str(restored_db), timeout=30)
        try:
            _integrity_check(connection)
            migration = _migration_version(connection)
        finally:
            connection.close()

        if target_dir.exists():
            os.replace(target_dir, old_dir)
        try:
            os.replace(temp_dir, target_dir)
        except Exception:
            if old_dir.exists() and not target_dir.exists():
                os.replace(old_dir, target_dir)
            raise
        shutil.rmtree(old_dir, ignore_errors=True)
    except Exception as exc:
        shutil.rmtree(temp_dir, ignore_errors=True)
        if isinstance(exc, BackupError):
            raise
        raise BackupError(ERR_RESTORE_FAILED, f"Restore thất bại: {exc}") from exc

    return {
        "target_dir": target_dir,
        "database": target_dir / db_name,
        "images_dir": target_dir / images_name,
        "images": restored_images,
        "migration": migration,
        "created_at": report["manifest"].get("created_at"),
    }


__all__ = [
    "BackupError",
    "BackupReport",
    "FileEntry",
    "create_backup",
    "restore_backup",
    "verify_backup",
]
