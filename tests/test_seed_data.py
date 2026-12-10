"""T12 pre-work - tests for the seed dry-run import planner.

Các test này không ghi database. Chúng khóa cách chuẩn hóa seed, kiểm ảnh,
map placeholder CVAT và phát hiện lỗi trước khi T12 ghép transaction thật.
"""

import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from seed_data import main, normalize_seed, parse_sources  # noqa: E402


def write_tiny_jpeg(path: Path) -> None:
    """Ghi JPEG 1x1 hợp lệ tối thiểu để test đọc kích thước/hash."""

    data = bytes.fromhex(
        "ffd8ffe000104a46494600010100000100010000ffdb004300"
        "080606070605080707070909080a0c140d0c0b0b0c1912130f"
        "141d1a1f1e1d1a1c1c20242e2720222c231c1c2837292c3031"
        "3434341f27393d38323c2e333432ffc0000b0800010001010111"
        "00ffc4001f00000105010101010101000000000000000001020304"
        "05060708090a0bffc400b5100002010303020403050504040000"
        "017d01020300041105122131410613516107227114328191a1"
        "082342b1c11552d1f02433627282090a161718191a2526272829"
        "2a3435363738393a434445464748494a535455565758595a6364"
        "65666768696a737475767778797a838485868788898a92939495"
        "969798999aa2a3a4a5a6a7a8a9aab2b3b4b5b6b7b8b9bac2c3"
        "c4c5c6c7c8c9cad2d3d4d5d6d7d8d9dae1e2e3e4e5e6e7e8e9"
        "eaf1f2f3f4f5f6f7f8f9faffda0008010100003f00d2cf20ffd9"
    )
    path.write_bytes(data)


def make_case(**overrides):
    values = {
        "case_id": "ADAS-001",
        "title": "Biển báo bị che",
        "question": "Có gán nhãn pedestrian không?",
        "project": "ADAS-2D-Street",
        "image_path": "data/images/adas_case_01.jpg",
        "cvat_link": "TBD_PENDING_T07_JOB_01_FRAME_001",
        "tags": ["Pedestrian", "bicycle", "pedestrian"],
        "reference_answer": "Không gán nhãn cho hình trên biển báo.",
        "guideline_ref": "R04",
        "status": "draft_for_review",
        "created_by": "Tạ Xuân Anh Vũ",
    }
    values.update(overrides)
    return values


class SeedWorkspace:
    """Tạo repo tạm với seed, ảnh và SOURCES.md tối thiểu."""

    def __init__(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "data" / "cases").mkdir(parents=True)
        (self.root / "data" / "images").mkdir(parents=True)
        (self.root / "data" / "SOURCES.md").write_text(
            "| STT | File ảnh | Chủ đề | Tác giả | Giấy phép | Nguồn |\n"
            "|---:|---|---|---|---|---|\n"
            "| 1 | `adas_case_01.jpg` | Biển báo | ŠJů | CC BY 4.0 | "
            "[Link](https://commons.wikimedia.org/wiki/File:test.jpg) |\n",
            encoding="utf-8",
        )
        write_tiny_jpeg(self.root / "data" / "images" / "adas_case_01.jpg")
        self.seed_path = self.root / "data" / "cases" / "seed_cases.json"

    def write(self, cases, raw=None) -> None:
        payload = raw if raw is not None else {"cases": cases}
        self.seed_path.write_text(
            json.dumps(payload, ensure_ascii=False), encoding="utf-8"
        )

    def run(self, **kwargs):
        return normalize_seed(
            seed_path=self.seed_path, root=self.root, **kwargs
        )

    def close(self) -> None:
        self.tmp.cleanup()


class SeedDataTests(unittest.TestCase):
    def setUp(self) -> None:
        self.workspace = SeedWorkspace()
        self.addCleanup(self.workspace.close)

    def test_real_seed_is_ready_but_cvat_pending(self):
        report = normalize_seed()

        summary = report["summary"]
        self.assertEqual(30, summary["total_cases"])
        self.assertEqual(30, summary["ready_cases"])
        self.assertEqual(0, summary["error_count"])
        self.assertEqual(30, summary["cvat_pending"])
        self.assertEqual(0, summary["cvat_provided"])
        self.assertEqual(0, summary["cvat_missing"])
        self.assertEqual(30, summary["images"])
        self.assertEqual(["ADAS-2D-Street"], summary["project_names"])

        for case in report["cases"]:
            self.assertTrue(case["ready"])
            self.assertEqual("open", case["status"])
            self.assertIsNone(case["cvat_url"])
            self.assertEqual("pending_verification", case["cvat_link_status"])
            self.assertIn(
                "cvat_link_pending", case["import_metadata"]
            )
            self.assertRegex(
                case["import_metadata"]["cvat_link_pending"],
                r"^TBD_PENDING_T07_",
            )
            attachment = case["attachments"][0]
            self.assertEqual(64, len(attachment["sha256"]))
            self.assertGreater(attachment["width"], 0)
            self.assertGreater(attachment["height"], 0)
            self.assertIn("data/images/", attachment["path"])

    def test_real_seed_hashes_match_files(self):
        import hashlib

        report = normalize_seed()
        for case in report["cases"]:
            attachment = case["attachments"][0]
            data = (ROOT / attachment["path"]).read_bytes()
            self.assertEqual(
                hashlib.sha256(data).hexdigest(), attachment["sha256"]
            )

    def test_placeholder_is_not_imported_as_url(self):
        self.workspace.write([make_case()])
        report = self.workspace.run()

        self.assertEqual(0, report["summary"]["error_count"])
        case = report["cases"][0]
        self.assertIsNone(case["cvat_url"])
        self.assertEqual("pending_verification", case["cvat_link_status"])
        self.assertEqual(
            "TBD_PENDING_T07_JOB_01_FRAME_001",
            case["import_metadata"]["cvat_link_pending"],
        )

    def test_valid_cvat_url_is_kept(self):
        url = "https://app.cvat.ai/tasks/12/jobs/42?frame=185"
        self.workspace.write([make_case(cvat_link=url)])
        report = self.workspace.run()

        self.assertEqual(0, report["summary"]["error_count"])
        case = report["cases"][0]
        self.assertEqual(url, case["cvat_url"])
        self.assertEqual("provided", case["cvat_link_status"])
        self.assertNotIn("cvat_link_pending", case["import_metadata"])

    def test_invalid_cvat_url_is_error(self):
        self.workspace.write(
            [make_case(cvat_link="https://evil.example/jobs/1?frame=2")]
        )
        report = self.workspace.run()

        self.assertEqual(1, report["summary"]["error_count"])
        self.assertEqual("CVAT_INVALID", report["errors"][0]["code"])
        self.assertFalse(report["cases"][0]["ready"])

    def test_missing_cvat_link_is_warning(self):
        self.workspace.write([make_case(cvat_link="")])
        report = self.workspace.run()

        self.assertEqual(0, report["summary"]["error_count"])
        case = report["cases"][0]
        self.assertIsNone(case["cvat_url"])
        self.assertEqual("missing", case["cvat_link_status"])
        self.assertIn("CVAT_MISSING", [w["code"] for w in report["warnings"]])

    def test_tags_are_trimmed_lowercased_and_deduplicated(self):
        self.workspace.write(
            [make_case(tags=[" Pedestrian ", "BICYCLE", "pedestrian", ""])]
        )
        report = self.workspace.run()

        self.assertEqual(["pedestrian", "bicycle"], report["cases"][0]["tags"])
        codes = [w["code"] for w in report["warnings"]]
        self.assertIn("TAG_DUPLICATE", codes)
        self.assertIn("TAG_EMPTY", codes)

    def test_missing_image_is_error(self):
        self.workspace.write(
            [make_case(image_path="data/images/missing.jpg")]
        )
        report = self.workspace.run()

        self.assertEqual(1, report["summary"]["error_count"])
        self.assertEqual("IMAGE_NOT_FOUND", report["errors"][0]["code"])

    def test_image_outside_data_images_is_error(self):
        outside = self.workspace.root / "secret.jpg"
        write_tiny_jpeg(outside)
        self.workspace.write([make_case(image_path="secret.jpg")])
        report = self.workspace.run()

        self.assertEqual(1, report["summary"]["error_count"])
        self.assertEqual("IMAGE_OUTSIDE_DATA", report["errors"][0]["code"])

    def test_unsupported_image_is_error(self):
        (self.workspace.root / "data" / "images" / "adas_case_01.jpg").write_text(
            "not an image", encoding="utf-8"
        )
        self.workspace.write([make_case()])
        report = self.workspace.run()

        self.assertEqual(1, report["summary"]["error_count"])
        self.assertEqual("IMAGE_UNSUPPORTED", report["errors"][0]["code"])

    def test_empty_image_is_error(self):
        (self.workspace.root / "data" / "images" / "adas_case_01.jpg").write_bytes(
            b""
        )
        self.workspace.write([make_case()])
        report = self.workspace.run()

        self.assertEqual(1, report["summary"]["error_count"])
        self.assertEqual("IMAGE_EMPTY", report["errors"][0]["code"])

    def test_duplicate_case_code_is_error(self):
        self.workspace.write(
            [make_case(case_id="ADAS-001"), make_case(case_id="ADAS-001")]
        )
        report = self.workspace.run()

        self.assertEqual(1, report["summary"]["error_count"])
        self.assertEqual("CASE_CODE_DUPLICATE", report["errors"][0]["code"])
        self.assertTrue(report["cases"][0]["ready"])
        self.assertFalse(report["cases"][1]["ready"])

    def test_invalid_case_code_is_error(self):
        self.workspace.write([make_case(case_id="case-1")])
        report = self.workspace.run()

        self.assertEqual(1, report["summary"]["error_count"])
        self.assertEqual("CASE_CODE_INVALID", report["errors"][0]["code"])

    def test_required_fields_cannot_be_blank(self):
        for field in ("title", "question", "project", "created_by", "image_path"):
            with self.subTest(field=field):
                self.workspace.write([make_case(**{field: "   "})])
                report = self.workspace.run()
                self.assertEqual(1, report["summary"]["error_count"])
                self.assertEqual("CASE_FIELD_EMPTY", report["errors"][0]["code"])

    def test_seed_status_must_be_draft_for_review(self):
        self.workspace.write([make_case(status="open")])
        report = self.workspace.run()

        self.assertEqual(1, report["summary"]["error_count"])
        self.assertEqual("CASE_STATUS", report["errors"][0]["code"])

    def test_reference_answer_becomes_notes(self):
        self.workspace.write([make_case()])
        report = self.workspace.run()

        notes = report["cases"][0]["reference_notes"]
        self.assertEqual(
            "Không gán nhãn cho hình trên biển báo.", notes["reference_answer"]
        )
        self.assertEqual("R04", notes["guideline_ref"])

    def test_missing_reference_answer_is_warning_and_null(self):
        self.workspace.write([make_case(reference_answer="   ")])
        report = self.workspace.run()

        self.assertEqual(0, report["summary"]["error_count"])
        self.assertIsNone(report["cases"][0]["reference_notes"])
        self.assertIn(
            "REFERENCE_NOTES_MISSING",
            [w["code"] for w in report["warnings"]],
        )

    def test_invalid_json_returns_error_report(self):
        self.workspace.seed_path.write_text("{bad", encoding="utf-8")
        report = self.workspace.run()

        self.assertEqual(0, report["summary"]["total_cases"])
        self.assertEqual("SEED_INVALID_JSON", report["errors"][0]["code"])

    def test_sources_parser_reads_license_and_url(self):
        sources = parse_sources(self.workspace.root / "data" / "SOURCES.md")

        self.assertIn("adas_case_01.jpg", sources)
        source = sources["adas_case_01.jpg"]
        self.assertEqual("ŠJů", source["author"])
        self.assertEqual("CC BY 4.0", source["license"])
        self.assertTrue(source["url"].startswith("https://commons.wikimedia.org/"))

    def test_cli_check_exit_code(self):
        self.workspace.write(
            [make_case(cvat_link="https://evil.example/jobs/1?frame=2")]
        )
        out = StringIO()
        with redirect_stdout(out):
            code = main(
                [
                    "--seed",
                    str(self.workspace.seed_path),
                    "--root",
                    str(self.workspace.root),
                    "--check",
                ]
            )
        self.assertEqual(1, code)
        self.assertIn("CVAT_INVALID", out.getvalue())

    def test_cli_json_output(self):
        self.workspace.write([make_case()])
        out = StringIO()
        with redirect_stdout(out):
            code = main(
                [
                    "--seed",
                    str(self.workspace.seed_path),
                    "--root",
                    str(self.workspace.root),
                    "--json",
                ]
            )

        self.assertEqual(0, code)
        report = json.loads(out.getvalue())
        self.assertEqual("dry_run", report["mode"])
        self.assertEqual(1, report["summary"]["ready_cases"])


if __name__ == "__main__":
    unittest.main()
