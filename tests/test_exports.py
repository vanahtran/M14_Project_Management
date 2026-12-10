"""T18 pre-work - tests for the release Markdown renderer.

Không cần T17 hay database: test dùng snapshot dict đúng hợp đồng ReleaseDetail
để khóa định dạng, escaping và mã lỗi export.
"""

import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from backend.services.export_service import (  # noqa: E402
    ERR_NOT_PUBLISHED,
    ERR_SNAPSHOT_INVALID,
    ERR_SNAPSHOT_SOURCE_MISSING,
    AttachmentRef,
    ExportError,
    render_release_markdown,
    verify_attachment_bytes,
)

SHA_A = "a" * 64
SHA_B = "b" * 64


def make_case(
    case_code="ADAS-001",
    title="Biển báo người đi bộ bị cột che",
    question="Hình người trên biển báo có gán nhãn pedestrian không?",
    cvat_url="https://app.cvat.ai/tasks/12/jobs/42?frame=185",
    attachments=None,
):
    if attachments is None:
        attachments = [
            {
                "id": 11,
                "filename": "adas_case_01.jpg",
                "sha256": SHA_A,
                "source_ref": "data/SOURCES.md#adas_case_01.jpg",
                "source_note": "Ảnh mẫu từ Wikimedia Commons; tác giả ŠJů; CC BY 4.0.",
            }
        ]
    return {
        "case_code": case_code,
        "project_id": 1,
        "project_name": "ADAS-2D-Street",
        "title": title,
        "description": "",
        "question": question,
        "category": "occlusion",
        "tags": ["pedestrian", "occlusion"],
        "cvat_url": cvat_url,
        "source_scene_key": f"image:{SHA_A}",
        "data_kind": "demo",
        "status": "resolved",
        "created_at": "2026-12-01T08:00:00.000Z",
        "updated_at": "2026-12-05T09:00:00.000Z",
        "creator": {"id": 7, "display_name": "Tạ Xuân Anh Vũ"},
        "attachments": attachments,
    }


def make_item(
    case=None,
    revision_id=201,
    revision_no=1,
    decision_text="Không gán nhãn pedestrian cho hình người trên biển báo.",
    rationale="Áp dụng quy tắc R04 cho hình ảnh quảng cáo.",
    guideline_ref="R02, R04",
    supersedes_revision_id=None,
):
    return {
        "id": 301,
        "case_id": 101,
        "revision_id": revision_id,
        "snapshot": {
            "schema_version": 1,
            "case": case or make_case(),
            "decision": {
                "id": revision_id,
                "case_id": 101,
                "revision_no": revision_no,
                "decision_text": decision_text,
                "rationale": rationale,
                "guideline_ref": guideline_ref,
                "approved_by": {"id": 2, "display_name": "Nguyễn Thế Tùng"},
                "approved_at": "2026-12-05T09:00:00.000Z",
                "supersedes_revision_id": supersedes_revision_id,
            },
        },
    }


def make_release(items=None):
    if items is None:
        items = [make_item()]
    return {
        "id": 5,
        "project_id": 1,
        "version_label": "v1",
        "status": "published",
        "row_version": 1,
        "change_reason": "Bản phát hành đầu tiên.",
        "guideline_markdown": "# Quy tắc chung\nKhông gán nhãn hình ảnh trên biển báo.",
        "supersedes_release_id": None,
        "created_by": {"id": 2, "display_name": "Nguyễn Thế Tùng"},
        "created_at": "2026-12-05T08:00:00.000Z",
        "published_by": {"id": 2, "display_name": "Nguyễn Thế Tùng"},
        "published_at": "2026-12-05T09:00:00.000Z",
        "is_current": True,
        "items": items,
    }


class ExportRendererTests(unittest.TestCase):
    def assert_export_error(self, code, http_status, func, *args, **kwargs):
        with self.assertRaises(ExportError) as ctx:
            func(*args, **kwargs)
        self.assertEqual(code, ctx.exception.code)
        self.assertEqual(http_status, ctx.exception.http_status)
        self.assertTrue(ctx.exception.message)

    def test_renders_release_header_case_and_decision(self):
        rendered = render_release_markdown(make_release())

        self.assertEqual("text/markdown; charset=utf-8", rendered.content_type)
        self.assertEqual(
            "guideline-ADAS-2D-Street-v1-release-5.md", rendered.filename
        )
        text = rendered.markdown
        self.assertIn("# ADAS-2D-Street — v1", text)
        self.assertIn("**Release ID:** 5", text)
        self.assertIn("**Số case:** 1", text)
        self.assertIn("## 1. ADAS-001 — Biển báo người đi bộ bị cột che", text)
        self.assertIn("**Revision:** r1 (id 201)", text)
        self.assertIn("### Câu hỏi", text)
        self.assertIn("Hình người trên biển báo", text)
        self.assertIn("### Quyết định", text)
        self.assertIn("Không gán nhãn pedestrian", text)
        self.assertIn("**Lý do:** Áp dụng quy tắc R04", text)
        self.assertIn("**Quy tắc:** R02, R04", text)
        self.assertIn("**Người duyệt:** Nguyễn Thế Tùng", text)
        self.assertIn("**Ngày duyệt:** 2026-12-05T09:00:00.000Z", text)
        self.assertIn("![adas_case_01.jpg](/api/attachments/11)", text)
        self.assertIn(f"SHA-256 `{SHA_A}`", text)
        self.assertIn("Nguồn: Ảnh mẫu từ Wikimedia Commons", text)
        self.assertIn("Hướng dẫn gốc của release", text)
        self.assertIn("Không gán nhãn hình ảnh trên biển báo.", text)
        self.assertIn("Task 12 · Job 42 · Frame 185", text)

    def test_attachments_are_deduplicated_for_route_verification(self):
        case = make_case(
            attachments=[
                {"id": 11, "filename": "a.jpg", "sha256": SHA_A},
                {"id": 11, "filename": "a.jpg", "sha256": SHA_A},
            ]
        )
        rendered = render_release_markdown(make_release([make_item(case=case)]))

        self.assertEqual(1, len(rendered.attachments))
        self.assertEqual(11, rendered.attachments[0].id)
        self.assertEqual(SHA_A, rendered.attachments[0].sha256)

    def test_same_attachment_id_with_different_hash_is_invalid(self):
        case = make_case(
            attachments=[
                {"id": 11, "filename": "a.jpg", "sha256": SHA_A},
                {"id": 11, "filename": "a.jpg", "sha256": SHA_B},
            ]
        )
        self.assert_export_error(
            ERR_SNAPSHOT_INVALID,
            409,
            render_release_markdown,
            make_release([make_item(case=case)]),
        )

    def test_output_is_deterministic(self):
        release = make_release()
        first = render_release_markdown(copy.deepcopy(release))
        second = render_release_markdown(copy.deepcopy(release))

        self.assertEqual(first.markdown, second.markdown)
        self.assertEqual(first.filename, second.filename)

    def test_updating_release_does_not_change_previous_snapshot_export(self):
        v1 = make_release()
        first = render_release_markdown(v1).markdown

        v11 = make_release(
            [
                make_item(
                    revision_id=202,
                    revision_no=2,
                    decision_text="Quyết định mới cho v1.1.",
                    supersedes_revision_id=201,
                )
            ]
        )
        v11["version_label"] = "v1.1"
        v11["id"] = 6
        render_release_markdown(v11)

        self.assertEqual(first, render_release_markdown(v1).markdown)

    def test_html_and_markdown_injection_is_escaped(self):
        case = make_case(
            title="<script>alert(1)</script> [click](https://evil.example)",
            question="# Heading giả\n- item giả\n<img src=x onerror=alert(1)>",
        )
        item = make_item(
            case=case,
            decision_text="[bấm](javascript:alert(1)) <b>đậm</b>",
            rationale="- không phải list",
        )
        text = render_release_markdown(make_release([item])).markdown

        self.assertNotIn("<script>", text)
        self.assertNotIn("<img", text)
        self.assertNotIn("<b>", text)
        self.assertNotIn("[bấm](javascript:", text)
        self.assertNotIn("[click](https://evil", text)
        self.assertIn("\\[click\\]", text)
        self.assertIn("\\# Heading giả", text)
        self.assertIn("\\- item giả", text)
        self.assertIn("\\[bấm\\]", text)

    def test_missing_attachment_is_source_missing(self):
        case = make_case(attachments=[])
        self.assert_export_error(
            ERR_SNAPSHOT_SOURCE_MISSING,
            409,
            render_release_markdown,
            make_release([make_item(case=case)]),
        )

    def test_bad_hash_is_source_missing(self):
        case = make_case(
            attachments=[{"id": 11, "filename": "a.jpg", "sha256": "abc"}]
        )
        self.assert_export_error(
            ERR_SNAPSHOT_SOURCE_MISSING,
            409,
            render_release_markdown,
            make_release([make_item(case=case)]),
        )

    def test_null_cvat_url_renders_explicitly(self):
        text = render_release_markdown(
            make_release([make_item(case=make_case(cvat_url=None))])
        ).markdown

        self.assertIn("**CVAT:** chưa có link.", text)
        self.assertNotIn("Mở CVAT", text)

    def test_invalid_cvat_url_is_snapshot_invalid(self):
        case = make_case(cvat_url="https://evil.example/jobs/1?frame=2")
        self.assert_export_error(
            ERR_SNAPSHOT_INVALID,
            409,
            render_release_markdown,
            make_release([make_item(case=case)]),
        )

    def test_draft_release_cannot_be_exported(self):
        release = make_release()
        release["status"] = "draft"
        self.assert_export_error(
            ERR_NOT_PUBLISHED, 409, render_release_markdown, release
        )

    def test_wrong_schema_version_is_invalid(self):
        item = make_item()
        item["snapshot"]["schema_version"] = 2
        self.assert_export_error(
            ERR_SNAPSHOT_INVALID,
            409,
            render_release_markdown,
            make_release([item]),
        )

    def test_missing_decision_text_is_invalid(self):
        item = make_item()
        item["snapshot"]["decision"]["decision_text"] = "   "
        self.assert_export_error(
            ERR_SNAPSHOT_INVALID,
            409,
            render_release_markdown,
            make_release([item]),
        )

    def test_empty_release_is_invalid(self):
        self.assert_export_error(
            ERR_SNAPSHOT_INVALID,
            422,
            render_release_markdown,
            make_release([]),
        )

    def test_filename_is_sanitized(self):
        release = make_release()
        release["version_label"] = "v1/β test"
        rendered = render_release_markdown(release)

        self.assertRegex(rendered.filename, r"^guideline-[\w.-]+\.md$")
        self.assertNotIn("/", rendered.filename)
        self.assertNotIn(" ", rendered.filename)

    def test_verify_attachment_bytes(self):
        import hashlib

        payload = b"image-bytes"
        ref = AttachmentRef(
            id=11,
            sha256=hashlib.sha256(payload).hexdigest(),
            filename="a.jpg",
            source_note=None,
        )

        verify_attachment_bytes([ref], lambda _ref: payload)

        with self.assertRaises(ExportError) as ctx:
            verify_attachment_bytes([ref], lambda _ref: None)
        self.assertEqual(ERR_SNAPSHOT_SOURCE_MISSING, ctx.exception.code)

        with self.assertRaises(ExportError) as ctx:
            verify_attachment_bytes([ref], lambda _ref: b"different")
        self.assertEqual(ERR_SNAPSHOT_SOURCE_MISSING, ctx.exception.code)

    def test_second_revision_renders_r2_and_supersedes(self):
        item = make_item(
            revision_id=202,
            revision_no=2,
            decision_text="Quyết định cập nhật.",
            supersedes_revision_id=201,
        )
        text = render_release_markdown(make_release([item])).markdown

        self.assertIn("**Revision:** r2 (id 202)", text)
        self.assertIn("**ID revision trước:** 201", text)

    def test_custom_cvat_host_must_be_explicitly_allowed(self):
        case = make_case(cvat_url="https://cvat.example.org/jobs/42?frame=2")
        release = make_release([make_item(case=case)])
        self.assert_export_error(ERR_SNAPSHOT_INVALID, 409, render_release_markdown, release)
        rendered = render_release_markdown(
            release, allowed_cvat_hosts=["cvat.example.org"]
        )
        self.assertIn("https://cvat.example.org/jobs/42?frame=2", rendered.markdown)

    def test_invalid_first_item_is_reported_as_snapshot_error(self):
        self.assert_export_error(
            ERR_SNAPSHOT_INVALID, 409, render_release_markdown, make_release([None])
        )

    def test_invalid_supersedes_id_is_rejected(self):
        item = make_item(supersedes_revision_id=True)
        self.assert_export_error(
            ERR_SNAPSHOT_INVALID, 409, render_release_markdown, make_release([item])
        )


if __name__ == "__main__":
    unittest.main()
