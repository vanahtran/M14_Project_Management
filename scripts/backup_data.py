#!/usr/bin/env python3
"""T22 - tạo backup SQLite + ảnh theo manifest hash.

Ví dụ:

    python scripts/backup_data.py --db data/app.db --images data/uploads \
        --out backups/2026-12-06
    python scripts/backup_data.py --verify backups/2026-12-06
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
    create_backup,
    verify_backup,
)


def _print_report(report: dict) -> None:
    manifest = report["manifest"]
    counts = manifest.get("counts", {})
    print(f"Backup: {report['backup_dir']}")
    print(f"- Database: {report['database'].size_bytes} bytes, sha256 {report['database'].sha256}")
    print(f"- Ảnh: {counts.get('images', len(report['images']))}")
    print(f"- Tạo lúc: {manifest.get('created_at')}")
    print(f"- Migration: {manifest.get('database', {}).get('migration')}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="T22: backup SQLite bằng backup API + ảnh kèm manifest hash."
    )
    parser.add_argument("--db", type=Path, default=ROOT / "data" / "app.db")
    parser.add_argument(
        "--images", type=Path, default=ROOT / "data" / "uploads"
    )
    parser.add_argument("--out", type=Path)
    parser.add_argument(
        "--verify",
        type=Path,
        help="Chỉ kiểm một backup đã có, không tạo mới.",
    )
    parser.add_argument(
        "--allow-empty-images",
        action="store_true",
        help="Cho phép thư mục ảnh rỗng (chỉ dùng khi chưa có ảnh).",
    )
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    try:
        if args.verify:
            report = verify_backup(args.verify)
            if args.json:
                print(
                    json.dumps(
                        {
                            "backup_dir": str(report["backup_dir"]),
                            "manifest": report["manifest"],
                            "database": report["database"].__dict__,
                            "images": [entry.__dict__ for entry in report["images"]],
                        },
                        ensure_ascii=False,
                        indent=2,
                        sort_keys=True,
                    )
                )
            else:
                _print_report(report)
            return 0

        if not args.out:
            parser.error("Cần --out khi tạo backup mới, hoặc dùng --verify.")

        report = create_backup(
            args.db,
            args.images,
            args.out,
            allow_empty_images=args.allow_empty_images,
        )
        if args.json:
            print(
                json.dumps(
                    {
                        "backup_dir": str(report.backup_dir),
                        "manifest": report.manifest,
                    },
                    ensure_ascii=False,
                    indent=2,
                    sort_keys=True,
                )
            )
        else:
            _print_report(
                {
                    "backup_dir": report.backup_dir,
                    "manifest": report.manifest,
                    "database": report.database,
                    "images": report.images,
                }
            )
        return 0
    except BackupError as exc:
        print(f"LỖI {exc.code}: {exc.message}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
