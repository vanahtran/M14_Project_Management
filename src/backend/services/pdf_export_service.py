"""T18 PDF renderer. Call only after authentication and loading a release snapshot."""

from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from .export_service import (
    ERR_EXPORT_UNAVAILABLE,
    ERR_SNAPSHOT_INVALID,
    ERR_SNAPSHOT_SOURCE_MISSING,
    ExportError,
    render_release_markdown,
    verify_attachment_bytes,
)
from .guideline_pdf import render_guideline

DEFAULT_FONT = Path(__file__).resolve().parents[1] / "assets/fonts/Lato-Regular.ttf"


def render_release_pdf(release, *, load_attachment, font_path=DEFAULT_FONT, allowed_cvat_hosts=None):
    """Return PDF bytes. Font must be an authorized Vietnamese-capable TTF.

    Image loader accepts an AttachmentRef and returns its immutable bytes or
    None. Missing/wrong hash aborts before generating the output. Uses the same
    snapshot validation as Markdown, never reads live case fields.
    """
    import hashlib

    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.utils import ImageReader
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer

    font_path = Path(font_path)
    if not font_path.is_file():
        raise ExportError(
            ERR_EXPORT_UNAVAILABLE,
            "Thiếu font PDF tiếng Việt trên máy chủ.",
            503,
        )
    font_bytes = font_path.read_bytes()
    font_name = "M14_" + hashlib.sha256(font_bytes).hexdigest()[:20]
    if font_name not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(TTFont(font_name, str(font_path)))
        variants = {}
        for suffix, filename in (
            ("bold", "Lato-Bold.ttf"), ("italic", "Lato-Italic.ttf"),
            ("boldItalic", "Lato-BoldItalic.ttf"),
        ):
            path = font_path.parent / filename if font_path == DEFAULT_FONT else font_path
            if not path.is_file():
                raise ExportError(
                    ERR_EXPORT_UNAVAILABLE,
                    f"Thiếu font PDF tiếng Việt: {filename}.",
                    503,
                )
            name = font_name + "_" + suffix
            pdfmetrics.registerFont(TTFont(name, str(path)))
            variants[suffix] = name
        pdfmetrics.registerFontFamily(font_name, normal=font_name, **variants)

    rendered = render_release_markdown(release, allowed_cvat_hosts=allowed_cvat_hosts)
    images = {}
    # Load each immutable attachment once; use exactly those bytes for hash and PDF.
    for ref in rendered.attachments:
        images[ref.id] = load_attachment(ref)
    verify_attachment_bytes(rendered.attachments, lambda ref: images[ref.id])

    buffer = BytesIO()
    document = SimpleDocTemplate(buffer, pagesize=A4, leftMargin=40, rightMargin=40,
                                 topMargin=40, bottomMargin=40)
    style = ParagraphStyle("M14Body", fontName=font_name, fontSize=10, leading=15,
                           alignment=TA_LEFT, textColor=colors.black, wordWrap="CJK")
    heading = ParagraphStyle("M14Heading", parent=style, fontSize=15, leading=21,
                             spaceBefore=10, spaceAfter=8)

    def text(value):
        return escape(str(value or "")).replace("\n", "<br/>")

    story = [
        Paragraph(text(f"Release {release['id']} — {release['version_label']}"), heading),
        Paragraph(text(f"Phát hành: {release['published_at']}"), style),
    ]
    publisher = release.get("published_by")
    if isinstance(publisher, dict):
        publisher = publisher.get("display_name")
    if publisher:
        story.append(Paragraph(text(f"Người phát hành: {publisher}"), style))
    if release.get("guideline_markdown"):
        story.append(Paragraph("Hướng dẫn của release", heading))
        try:
            story.extend(
                render_guideline(
                    release["guideline_markdown"],
                    body_style=style,
                    heading_style=heading,
                    width=A4[0] - 80,
                )
            )
        except ValueError as exc:
            raise ExportError(
                ERR_SNAPSHOT_INVALID,
                "Guideline Markdown có cấu trúc chưa hỗ trợ.",
                422,
            ) from exc
    max_width = A4[0] - 80
    max_height = A4[1] - 160
    for item in release["items"]:
        case, decision = item["snapshot"]["case"], item["snapshot"]["decision"]
        story.append(Paragraph(text(f"{case['case_code']} — {case['title']}"), heading))
        story.append(Paragraph(text(f"Dự án: {case.get('project_name', '')}"), style))
        story.append(Paragraph(text(f"Câu hỏi: {case['question']}"), style))
        if case.get("cvat_url"):
            story.append(Paragraph(text(f"CVAT: {case['cvat_url']}"), style))
        for attachment in case["attachments"]:
            raw = images[attachment["id"]]
            try:
                width, height = ImageReader(BytesIO(raw)).getSize()
                if width <= 0 or height <= 0:
                    raise ValueError("invalid image dimensions")
            except Exception as exc:
                raise ExportError(ERR_SNAPSHOT_SOURCE_MISSING,
                                  f"Ảnh {attachment['id']} không đọc được.", 409) from exc
            scale = min(max_width / width, max_height / height, 1)
            story.extend([Spacer(1, 6), Image(BytesIO(raw), width=width * scale,
                                             height=height * scale),
                          Paragraph(text(f"Nguồn: {attachment.get('source_note', '')}"), style)])
        approver = decision["approved_by"]
        if isinstance(approver, dict):
            approver = approver.get("display_name", "")
        for label, value in (
            ("Revision", f"r{decision['revision_no']} (id {decision['id']})"),
            ("Quyết định", decision["decision_text"]),
            ("Lý do", decision["rationale"]),
            ("Quy tắc", decision["guideline_ref"]),
            ("Người duyệt", approver),
            ("Ngày duyệt", decision["approved_at"]),
            ("ID revision trước", decision.get("supersedes_revision_id") or "—"),
        ):
            story.append(Paragraph(text(f"{label}: {value}"), style))
        story.append(Spacer(1, 10))
    document.build(story)
    return buffer.getvalue()
