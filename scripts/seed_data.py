#!/usr/bin/env python3
"""T12 dry-run: kiểm và chuẩn hóa seed case trước khi import database.

Script này **không ghi database**. Nó đọc ``data/cases/seed_cases.json``,
kiểm ảnh/hash/nguồn, map placeholder CVAT sang ``cvat_url=null`` và in ra
import plan để Minh/T12 ghép vào transaction thật sau khi T09 có model.

Ví dụ:

    python scripts/seed_data.py
    python scripts/seed_data.py --json
    python scripts/seed_data.py --out work/seed-plan.json --check
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from backend.services.cvat_url import (  # noqa: E402
    allowed_hosts_from_env,
    is_cvat_placeholder,
    parse_cvat_url,
)

MAX_IMAGE_BYTES = 5 * 1024 * 1024
MAX_IMAGE_PIXELS = 40_000_000
MAX_TAGS = 10
MAX_TAG_LENGTH = 40
CASE_CODE_RE = re.compile(r"^ADAS-\d{3}$")
SOURCE_LINK_RE = re.compile(r"\((https?://[^)]+)\)")
JPEG_SOF_MARKERS = {
    0xC0,
    0xC1,
    0xC2,
    0xC3,
    0xC5,
    0xC6,
    0xC7,
    0xC9,
    0xCA,
    0xCB,
    0xCD,
    0xCE,
    0xCF,
}


class SeedCaseError(Exception):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


def repo_relative(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def load_seed(seed_path: Path) -> dict:
    try:
        data = json.loads(seed_path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise SeedCaseError("SEED_NOT_FOUND", f"Không thấy seed: {seed_path}") from exc
    except json.JSONDecodeError as exc:
        raise SeedCaseError("SEED_INVALID_JSON", f"Seed không phải JSON: {exc}") from exc

    if not isinstance(data, dict) or not isinstance(data.get("cases"), list):
        raise SeedCaseError(
            "SEED_INVALID_SHAPE",
            "Seed phải là object có trường cases là list.",
        )
    return data


def parse_sources(sources_path: Path) -> dict[str, dict[str, str]]:
    """Đọc bảng mục 1 của data/SOURCES.md theo tên file ảnh."""

    if not sources_path.exists():
        return {}

    sources: dict[str, dict[str, str]] = {}
    for line in sources_path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue

        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 6:
            continue

        filename = cells[1].strip("` ")
        if not filename.startswith("adas_case_"):
            continue

        link_match = SOURCE_LINK_RE.search(cells[5])
        sources[filename] = {
            "topic": cells[2],
            "author": cells[3],
            "license": cells[4],
            "url": link_match.group(1) if link_match else "",
        }
    return sources


def _png_dimensions(data: bytes) -> tuple[int, int] | None:
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if data[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def _jpeg_dimensions(data: bytes) -> tuple[int, int] | None:
    if len(data) < 4 or data[:2] != b"\xff\xd8":
        return None

    index = 2
    while index + 9 < len(data):
        if data[index] != 0xFF:
            index += 1
            continue

        marker = data[index + 1]
        index += 2

        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            continue

        if index + 2 > len(data):
            break

        segment_length = int.from_bytes(data[index : index + 2], "big")
        if segment_length < 2 or index + segment_length > len(data):
            break

        if marker in JPEG_SOF_MARKERS:
            height = int.from_bytes(data[index + 3 : index + 5], "big")
            width = int.from_bytes(data[index + 5 : index + 7], "big")
            return width, height

        index += segment_length

    return None


def image_metadata(path: Path) -> dict:
    if not path.exists() or not path.is_file():
        raise SeedCaseError("IMAGE_NOT_FOUND", f"Không thấy ảnh: {path}")

    data = path.read_bytes()
    size_bytes = len(data)
    if size_bytes == 0:
        raise SeedCaseError("IMAGE_EMPTY", f"Ảnh rỗng: {path}")
    if size_bytes > MAX_IMAGE_BYTES:
        raise SeedCaseError(
            "IMAGE_TOO_LARGE",
            f"Ảnh quá 5 MiB: {path} ({size_bytes} bytes)",
        )

    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        mime_type = "image/png"
        dimensions = _png_dimensions(data)
    elif data.startswith(b"\xff\xd8\xff"):
        mime_type = "image/jpeg"
        dimensions = _jpeg_dimensions(data)
    else:
        raise SeedCaseError(
            "IMAGE_UNSUPPORTED",
            f"Chỉ nhận JPEG/PNG: {path}",
        )

    if dimensions is None or dimensions[0] <= 0 or dimensions[1] <= 0:
        raise SeedCaseError(
            "IMAGE_DIMENSIONS",
            f"Không đọc được kích thước ảnh: {path}",
        )

    width, height = dimensions
    if width * height > MAX_IMAGE_PIXELS:
        raise SeedCaseError(
            "IMAGE_TOO_MANY_PIXELS",
            f"Ảnh quá 40 triệu pixel: {path} ({width}x{height})",
        )

    return {
        "original_filename": path.name,
        "mime_type": mime_type,
        "size_bytes": size_bytes,
        "sha256": hashlib.sha256(data).hexdigest(),
        "width": width,
        "height": height,
    }


def _required_text(
    value: object,
    field: str,
    max_length: int,
    case_id: str,
) -> str:
    if not isinstance(value, str):
        raise SeedCaseError(
            "CASE_FIELD_TYPE",
            f"{case_id}: {field} phải là chuỗi.",
        )
    text = value.strip()
    if not text:
        raise SeedCaseError(
            "CASE_FIELD_EMPTY",
            f"{case_id}: {field} không được để trống.",
        )
    if len(text) > max_length:
        raise SeedCaseError(
            "CASE_FIELD_TOO_LONG",
            f"{case_id}: {field} dài quá {max_length} ký tự.",
        )
    return text


def _normalize_tags(raw_tags: object, case_id: str, warnings: list[dict]) -> list[str]:
    if not isinstance(raw_tags, list):
        raise SeedCaseError("TAGS_TYPE", f"{case_id}: tags phải là list.")

    tags: list[str] = []
    seen: set[str] = set()
    for raw in raw_tags:
        if not isinstance(raw, str) or not raw.strip():
            warnings.append(
                {
                    "code": "TAG_EMPTY",
                    "case_id": case_id,
                    "message": f"{case_id}: bỏ tag rỗng/không phải chuỗi.",
                }
            )
            continue

        tag = raw.strip().lower()
        if len(tag) > MAX_TAG_LENGTH:
            raise SeedCaseError(
                "TAG_TOO_LONG",
                f"{case_id}: tag dài quá {MAX_TAG_LENGTH} ký tự: {tag}",
            )
        if tag in seen:
            warnings.append(
                {
                    "code": "TAG_DUPLICATE",
                    "case_id": case_id,
                    "message": f"{case_id}: bỏ tag trùng: {tag}",
                }
            )
            continue

        seen.add(tag)
        tags.append(tag)

    if len(tags) > MAX_TAGS:
        raise SeedCaseError(
            "TOO_MANY_TAGS",
            f"{case_id}: có hơn {MAX_TAGS} tag.",
        )
    return tags


def _classify_cvat(
    raw_link: object,
    case_id: str,
    allowed_hosts: tuple[str, ...],
    warnings: list[dict],
) -> tuple[str | None, str, str | None]:
    if raw_link is None or (isinstance(raw_link, str) and not raw_link.strip()):
        warnings.append(
            {
                "code": "CVAT_MISSING",
                "case_id": case_id,
                "message": f"{case_id}: chưa có link CVAT.",
            }
        )
        return None, "missing", None

    if not isinstance(raw_link, str):
        raise SeedCaseError(
            "CVAT_TYPE",
            f"{case_id}: cvat_link phải là chuỗi hoặc null.",
        )

    link = raw_link.strip()
    if is_cvat_placeholder(link):
        warnings.append(
            {
                "code": "CVAT_PENDING_T07",
                "case_id": case_id,
                "message": f"{case_id}: giữ placeholder CVAT trong metadata, cvat_url=null.",
            }
        )
        return None, "pending_verification", link

    info = parse_cvat_url(link, allowed_hosts)
    if not info.ok:
        raise SeedCaseError(
            "CVAT_INVALID",
            f"{case_id}: link CVAT không hợp lệ ({info.reason}): {link}",
        )
    return link, "provided", None


def _normalize_case(
    raw: object,
    index: int,
    *,
    root: Path,
    sources: dict[str, dict[str, str]],
    allowed_hosts: tuple[str, ...],
    seen_codes: set[str],
    warnings: list[dict],
) -> dict:
    if not isinstance(raw, dict):
        raise SeedCaseError(
            "CASE_NOT_OBJECT",
            f"Case #{index} không phải object.",
        )

    case_id = raw.get("case_id")
    if not isinstance(case_id, str) or not CASE_CODE_RE.match(case_id):
        raise SeedCaseError(
            "CASE_CODE_INVALID",
            f"Case #{index}: case_id phải có dạng ADAS-xxx.",
        )
    if case_id in seen_codes:
        raise SeedCaseError(
            "CASE_CODE_DUPLICATE",
            f"{case_id}: case_id bị trùng.",
        )
    seen_codes.add(case_id)

    title = _required_text(raw.get("title"), "title", 200, case_id)
    question = _required_text(raw.get("question"), "question", 10_000, case_id)
    project = _required_text(raw.get("project"), "project", 120, case_id)
    created_by = _required_text(raw.get("created_by"), "created_by", 120, case_id)
    image_path_raw = _required_text(raw.get("image_path"), "image_path", 500, case_id)

    status = raw.get("status")
    if status != "draft_for_review":
        raise SeedCaseError(
            "CASE_STATUS",
            f"{case_id}: seed phải ở status draft_for_review, đang là {status!r}.",
        )

    tags = _normalize_tags(raw.get("tags"), case_id, warnings)
    cvat_url, cvat_status, cvat_pending = _classify_cvat(
        raw.get("cvat_link"), case_id, allowed_hosts, warnings
    )

    image_path = (root / image_path_raw).resolve()
    images_root = (root / "data" / "images").resolve()
    if not image_path.is_relative_to(images_root):
        raise SeedCaseError(
            "IMAGE_OUTSIDE_DATA",
            f"{case_id}: image_path phải nằm trong data/images/.",
        )

    image = image_metadata(image_path)
    image["path"] = repo_relative(image_path, root)

    source = sources.get(image_path.name)
    if source is None:
        warnings.append(
            {
                "code": "SOURCE_MISSING",
                "case_id": case_id,
                "message": f"{case_id}: không thấy dòng nguồn cho {image_path.name}.",
            }
        )
        source = {"topic": "", "author": "", "license": "", "url": ""}

    source_note_parts = ["Ảnh mẫu từ Wikimedia Commons"]
    if source.get("author"):
        source_note_parts.append(f"tác giả {source['author']}")
    if source.get("license"):
        source_note_parts.append(f"giấy phép {source['license']}")
    if source.get("url"):
        source_note_parts.append(source["url"])
    source_note = "; ".join(source_note_parts)
    if len(source_note) > 2000:
        raise SeedCaseError(
            "SOURCE_NOTE_TOO_LONG",
            f"{case_id}: source_note dài quá 2000 ký tự.",
        )

    image.update(
        {
            "source_ref": f"data/SOURCES.md#{image_path.name}",
            "source_note": source_note,
        }
    )

    reference_notes = None
    reference_answer = raw.get("reference_answer")
    guideline_ref = raw.get("guideline_ref")
    if isinstance(reference_answer, str) and reference_answer.strip():
        reference_notes = {
            "reference_answer": reference_answer.strip(),
            "guideline_ref": (
                guideline_ref.strip()
                if isinstance(guideline_ref, str) and guideline_ref.strip()
                else None
            ),
        }
    else:
        warnings.append(
            {
                "code": "REFERENCE_NOTES_MISSING",
                "case_id": case_id,
                "message": f"{case_id}: không có reference_answer; reference_notes=null.",
            }
        )

    import_metadata = {
        "source_file": "data/cases/seed_cases.json",
        "source_author": created_by,
        "source_status": status,
        "source_topic": source.get("topic") or None,
    }
    if cvat_pending is not None:
        import_metadata["cvat_link_pending"] = cvat_pending

    return {
        "case_code": case_id,
        "project_name": project,
        "title": title,
        "description": "",
        "question": question,
        "category": None,
        "tags": tags,
        "cvat_url": cvat_url,
        "cvat_link_status": cvat_status,
        "source_scene_key": f"image:{image['sha256']}",
        "status": "open",
        "data_kind": "demo",
        "reference_notes": reference_notes,
        "import_metadata": import_metadata,
        "attachments": [image],
        "ready": True,
    }


def normalize_seed(
    seed_path: Path = ROOT / "data" / "cases" / "seed_cases.json",
    root: Path = ROOT,
    allowed_hosts: tuple[str, ...] | None = None,
) -> dict:
    """Trả về import plan dry-run; không ghi database."""

    seed_path = Path(seed_path)
    root = Path(root)
    allowed_hosts = tuple(allowed_hosts or allowed_hosts_from_env())

    warnings: list[dict] = []
    errors: list[dict] = []
    cases: list[dict] = []
    seen_codes: set[str] = set()

    try:
        seed = load_seed(seed_path)
    except SeedCaseError as exc:
        return {
            "schema_version": 1,
            "mode": "dry_run",
            "source": repo_relative(seed_path, root),
            "summary": {
                "total_cases": 0,
                "ready_cases": 0,
                "error_count": 1,
                "warning_count": 0,
                "project_names": [],
                "cvat_pending": 0,
                "cvat_provided": 0,
                "cvat_missing": 0,
                "images": 0,
            },
            "projects": [],
            "cases": [],
            "errors": [{"code": exc.code, "message": exc.message, "case_id": None}],
            "warnings": [],
        }

    sources = parse_sources(root / "data" / "SOURCES.md")
    if not sources:
        warnings.append(
            {
                "code": "SOURCES_EMPTY",
                "case_id": None,
                "message": "Không đọc được bảng nguồn data/SOURCES.md.",
            }
        )

    raw_cases = seed["cases"]
    for index, raw in enumerate(raw_cases, start=1):
        case_id = raw.get("case_id") if isinstance(raw, dict) else None
        try:
            case = _normalize_case(
                raw,
                index,
                root=root,
                sources=sources,
                allowed_hosts=allowed_hosts,
                seen_codes=seen_codes,
                warnings=warnings,
            )
            cases.append(case)
        except SeedCaseError as exc:
            errors.append(
                {
                    "code": exc.code,
                    "case_id": case_id if isinstance(case_id, str) else None,
                    "message": exc.message,
                }
            )
            cases.append(
                {
                    "case_code": case_id if isinstance(case_id, str) else None,
                    "ready": False,
                }
            )

    ready_cases = sum(1 for case in cases if case.get("ready"))
    projects = Counter(
        case["project_name"] for case in cases if case.get("ready")
    )
    cvat_statuses = Counter(
        case.get("cvat_link_status")
        for case in cases
        if case.get("ready")
    )
    image_count = sum(
        len(case.get("attachments", [])) for case in cases if case.get("ready")
    )

    return {
        "schema_version": 1,
        "mode": "dry_run",
        "source": repo_relative(seed_path, root),
        "summary": {
            "total_cases": len(raw_cases),
            "ready_cases": ready_cases,
            "error_count": len(errors),
            "warning_count": len(warnings),
            "project_names": sorted(projects),
            "cvat_pending": cvat_statuses.get("pending_verification", 0),
            "cvat_provided": cvat_statuses.get("provided", 0),
            "cvat_missing": cvat_statuses.get("missing", 0),
            "images": image_count,
        },
        "projects": [
            {"name": name, "case_count": count}
            for name, count in sorted(projects.items())
        ],
        "cases": cases,
        "errors": errors,
        "warnings": warnings,
    }


def write_report(report: dict, out_path: Path) -> None:
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def print_summary(report: dict) -> None:
    summary = report["summary"]
    print(
        "Seed dry-run: {total_cases} case, {images} ảnh, "
        "{error_count} lỗi, {warning_count} cảnh báo".format(**summary)
    )
    print(
        "- CVAT: {cvat_pending} pending, {cvat_provided} provided, "
        "{cvat_missing} missing".format(**summary)
    )
    print(
        "- Dự án: "
        + (
            ", ".join(
                f"{project['name']} ({project['case_count']})"
                for project in report["projects"]
            )
            or "(không có)"
        )
    )
    print(f"- Sẵn sàng import: {summary['ready_cases']}/{summary['total_cases']}")

    for error in report["errors"][:10]:
        print(f"  LỖI {error['code']}: {error['message']}")
    if len(report["errors"]) > 10:
        print(f"  ... còn {len(report['errors']) - 10} lỗi khác")

    if report["warnings"]:
        print(f"  Cảnh báo đầu tiên: {report['warnings'][0]['message']}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="T12 dry-run: kiểm và chuẩn hóa seed case (không ghi DB)."
    )
    parser.add_argument(
        "--seed",
        type=Path,
        default=ROOT / "data" / "cases" / "seed_cases.json",
    )
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--json", action="store_true", help="In toàn bộ report JSON.")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Trả exit code 1 nếu có lỗi.",
    )
    parser.add_argument(
        "--allowed-host",
        action="append",
        dest="allowed_hosts",
        help="Host CVAT được phép; lặp lại nhiều lần. Mặc định đọc CVAT_ALLOWED_HOSTS.",
    )
    args = parser.parse_args(argv)

    report = normalize_seed(
        seed_path=args.seed,
        root=args.root,
        allowed_hosts=tuple(args.allowed_hosts) if args.allowed_hosts else None,
    )

    if args.out:
        write_report(report, args.out)

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        print_summary(report)

    return 1 if args.check and report["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
