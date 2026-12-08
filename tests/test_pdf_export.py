"""PDF tests use a locally installed font; they are not release acceptance."""
import copy
import hashlib
from io import BytesIO
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from backend.services.export_service import ExportError
from backend.services.pdf_export_service import DEFAULT_FONT, render_release_pdf
from test_exports import make_release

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
                render_release_pdf(self.release, load_attachment=lambda ref: data,
                                   font_path=FONT)

    def test_draft_does_not_export(self):
        release = copy.deepcopy(self.release)
        release["status"] = "draft"
        with self.assertRaises(ExportError):
            render_release_pdf(release, load_attachment=lambda ref: self.data,
                               font_path=FONT)
