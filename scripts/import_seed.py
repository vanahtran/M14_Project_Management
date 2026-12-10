#!/usr/bin/env python3
"""Import the normalized demo seed into an explicitly selected SQLite database."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from seed_data import normalize_seed
from sqlalchemy.exc import SQLAlchemyError

from backend.config import Settings
from backend.services.seed_import_service import SeedImportError, import_seed_plan


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--db", type=Path, required=True, help="Existing migrated SQLite file"
    )
    parser.add_argument(
        "--images", type=Path, required=True, help="The application's UPLOAD_DIR"
    )
    parser.add_argument(
        "--user", required=True, help="Existing active username owning imported cases"
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=ROOT,
        help="Source checkout containing data/images and SOURCES.md",
    )
    parser.add_argument(
        "--seed",
        type=Path,
        help="Seed JSON; default: <root>/data/cases/seed_cases.json",
    )
    parser.add_argument(
        "--allowed-host",
        action="append",
        help="CVAT host; repeat if needed, same as app configuration",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Write the entire batch; default is a read-only preview",
    )
    parser.add_argument(
        "--json", action="store_true", help="Print a machine-readable result"
    )
    args = parser.parse_args(argv)
    try:
        root = args.root.resolve()
        settings = Settings(
            database_url=f"sqlite:///{args.db.resolve().as_posix()}",
            upload_dir=args.images.resolve(),
            cvat_allowed_hosts=tuple(args.allowed_host)
            if args.allowed_host
            else Settings.from_env().cvat_allowed_hosts,
        )
        plan = normalize_seed(
            args.seed or root / "data" / "cases" / "seed_cases.json",
            root=root,
            allowed_hosts=settings.cvat_allowed_hosts,
        )
        report = import_seed_plan(
            settings, plan, source_root=root, username=args.user, apply=args.apply
        )
    except SeedImportError as exc:
        report = {
            "status": "error",
            "inserted": 0,
            "error": {
                "code": exc.code,
                "message": exc.message,
                "case_codes": exc.case_codes,
            },
        }
    except (OSError, SQLAlchemyError, ValueError):
        report = {
            "status": "error",
            "inserted": 0,
            "error": {
                "code": "IMPORT_FAILED",
                "message": "Import failed; verify database, image storage and inputs. No partial DB batch was committed.",
            },
        }
    if args.json or report["status"] == "error":
        # ASCII JSON also survives Windows subprocess pipes without UTF-8 mode.
        print(json.dumps(report, ensure_ascii=True, sort_keys=True))
    else:
        print(
            f"Seed {report['mode']}: total={report['total']} inserted={report['inserted']} would_insert={report['would_insert']} unchanged={report['unchanged']} copied_images={report['copied_images']} cvat_pending={report['cvat_pending']}"
        )
    return 0 if report["status"] == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
