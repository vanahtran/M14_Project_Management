"""PDF tests use a locally installed font; they are not release acceptance."""
import copy
import hashlib
import sys
import unittest
from io import BytesIO
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from test_exports import make_release

from backend.services.export_service import ExportError
from backend.services.guideline_pdf import render_guideline
from backend.services.pdf_export_service import DEFAULT_FONT, render_release_pdf

FONT = DEFAULT_FONT
try:
    import reportlab  # noqa: F401
    from PIL import Image
    AVAILABLE = FONT.is_file()
except ImportError:
    AVAILABLE = False


@unittest.skipUnless(AVAILABLE, "ReportLab, Pillow and local test font are required")
class PdfExportTests(unittest.TestCase):
    def setUp(self):
        image = BytesIO()
        Image.new("RGB", (20, 10), "red").save(image, format="PNG")
        self.data = image.getvalue()
        self.release = make_release()
        self.release["items"][0]["snapshot"]["case"]["attachments"][0]["sha256"] = (
            hashlib.sha256(self.data).hexdigest()
        )

    def test_pdf_embeds_font_and_image(self):
        pdf = render_release_pdf(self.release, load_attachment=lambda ref: self.data,
                                 font_path=FONT)
        self.assertTrue(pdf.startswith(b"%PDF"))
        self.assertIn(b"/FontFile2", pdf)
        self.assertIn(b"/Subtype /Image", pdf)

    def test_missing_or_changed_image_stops_export(self):
        for data in (None, b"bad"):
            with self.subTest(data=data), self.assertRaises(ExportError):
                render_release_pdf(self.release,
                                   load_attachment=lambda ref, data=data: data,
                                   font_path=FONT)

    def test_draft_does_not_export(self):
        release = copy.deepcopy(self.release)
        release["status"] = "draft"
        with self.assertRaises(ExportError):
            render_release_pdf(release, load_attachment=lambda ref: self.data,
                               font_path=FONT)

    def test_missing_font_is_a_stable_export_error(self):
        with self.assertRaises(ExportError) as error:
            render_release_pdf(
                self.release,
                load_attachment=lambda ref: self.data,
                font_path=FONT.parent / "missing-font.ttf",
            )
        self.assertEqual(("EXPORT_UNAVAILABLE", 503),
                         (error.exception.code, error.exception.http_status))

    def test_guideline_markdown_and_table_render(self):
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.platypus import LongTable, Paragraph

        styles = getSampleStyleSheet()
        markdown = (
            "# Quy tắc\n\nĐường **đậm**, *nghiêng*, [nguồn](https://example.org).\n\n"
            "| Mã | Ý nghĩa |\n|---|---|\n| R01 | Người đi bộ |\n\n"
            "1. Đầu tiên\n2. Tiếp theo\n"
        )
        blocks = render_guideline(markdown, body_style=styles["BodyText"],
                                  heading_style=styles["Heading1"], width=450)
        paragraphs = [x.text for x in blocks if isinstance(x, Paragraph)]
        self.assertTrue(any("<b>đậm</b>" in p and "<i>nghiêng</i>" in p for p in paragraphs))
        self.assertTrue(any('href="https://example.org"' in p for p in paragraphs))
        self.assertTrue(any("1. Đầu tiên" in p for p in paragraphs))
        self.assertTrue(any("2. Tiếp theo" in p for p in paragraphs))
        self.assertTrue(any(isinstance(x, LongTable) for x in blocks))
        self.release["guideline_markdown"] = markdown
        pdf = render_release_pdf(self.release, load_attachment=lambda ref: self.data)
        self.assertTrue(pdf.startswith(b"%PDF"))

    def test_invalid_image_even_with_matching_hash_is_rejected(self):
        self.release["items"][0]["snapshot"]["case"]["attachments"][0]["sha256"] = (
            hashlib.sha256(b"not an image").hexdigest()
        )
        with self.assertRaises(ExportError) as error:
            render_release_pdf(self.release, load_attachment=lambda ref: b"not an image")
        self.assertEqual("SNAPSHOT_SOURCE_MISSING", error.exception.code)
