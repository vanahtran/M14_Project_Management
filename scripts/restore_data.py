#!/usr/bin/env python3
"""T22 - verify và restore backup SQLite + ảnh vào thư mục đích.

Ví dụ:

    python scripts/restore_data.py --backup backups/2026-12-06 \
        --target work/restore-check --check-only
    python scripts/restore_data.py --backup backups/2026-12-06 \
        --target work/restore-check
    python scripts/restore_data.py --backup backups/2026-12-06 \
        --target work/restore-check --force
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from backend.services.backup_service import (  # noqa: E402
    BackupError,
    restore_backup,
    verify_backup,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="T22: verify/restore backup SQLite + ảnh."
    )
    parser.add_argument("--backup", type=Path, required=True)
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument(
        "--check-only",
        action="store_true",
        help="Chỉ verify backup, không ghi thư mục đích.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Ghi đè thư mục đích đã có dữ liệu (sau khi tự kiểm backup).",
    )
    parser.add_argument("--db-name", default="app.db")
    parser.add_argument("--images-name", default="uploads")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    try:
        if args.check_only:
            report = verify_backup(args.backup)
            payload = {
                "ok": True,
                "backup_dir": str(report["backup_dir"]),
                "created_at": report["manifest"].get("created_at"),
                "database": report["database"].__dict__,
                "images": len(report["images"]),
                "migration": report["migration"],
            }
        else:
            report = restore_backup(
                args.backup,
                args.target,
                force=args.force,
                db_name=args.db_name,
                images_name=args.images_name,
            )
            payload = {
                "ok": True,
                "target_dir": str(report["target_dir"]),
                "database": str(report["database"]),
                "images_dir": str(report["images_dir"]),
                "images": report["images"],
                "migration": report["migration"],
                "created_at": report["created_at"],
            }

        if args.json:
            print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
        elif args.check_only:
            print(f"Backup hợp lệ: {args.backup}")
            print(f"- Database: {payload['database']['size_bytes']} bytes")
            print(f"- Ảnh: {payload['images']}")
            print(f"- Migration: {payload['migration']}")
        else:
            print(f"Restore xong: {payload['target_dir']}")
            print(f"- Database: {payload['database']}")
            print(f"- Ảnh: {payload['images']} trong {payload['images_dir']}")
            print(f"- Migration: {payload['migration']}")
        return 0
    except BackupError as exc:
        print(f"LỖI {exc.code}: {exc.message}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
