"""Render common Markdown guideline constructs as ReportLab flowables."""
from urllib.parse import urlsplit
from xml.sax.saxutils import escape, quoteattr

from markdown_it import MarkdownIt
from reportlab.lib import colors
from reportlab.platypus import LongTable, Paragraph, Preformatted, Spacer, TableStyle


def _inline(children):
    result = []
    link_stack = []
    for token in children or ():
        kind = token.type
        if kind in ("text", "code_inline", "html_inline"):
            result.append(escape(token.content))
        elif kind in ("softbreak", "hardbreak"):
            result.append("<br/>")
        elif kind in ("strong_open", "strong_close"):
            result.append("<b>" if kind.endswith("_open") else "</b>")
        elif kind in ("em_open", "em_close"):
            result.append("<i>" if kind.endswith("_open") else "</i>")
        elif kind == "link_open":
            href = token.attrGet("href") or ""
            safe = urlsplit(href).scheme.lower() in ("http", "https", "mailto")
            link_stack.append(safe)
            if safe:
                result.append("<link href=" + quoteattr(href) + ">")
        elif kind == "link_close":
            if link_stack.pop():
                result.append("</link>")
        elif kind == "image":
            # Do not fetch arbitrary external resources; retain the alt text.
            result.append(escape(token.content or "[image]"))
        else:
            raise ValueError(f"Unsupported inline Markdown token: {kind}")
    return "".join(result)


def render_guideline(markdown, *, body_style, heading_style, width):
    """Render headings, paragraphs, lists, tables, links, emphasis and code.

    Raw HTML is disabled and shown as text. Unsupported constructs raise a
    ValueError instead of silently dropping source content.
    """
    parser = MarkdownIt("commonmark", {"html": False}).enable("table")
    tokens = parser.parse(markdown)
    flowables = []
    i = 0
    list_stack = []
    item_prefix = None
    while i < len(tokens):
        token = tokens[i]
        kind = token.type
        if kind == "heading_open":
            i += 1
            flowables.append(Paragraph(_inline(tokens[i].children), heading_style))
        elif kind == "paragraph_open":
            i += 1
            content = _inline(tokens[i].children)
            if item_prefix is not None:
                content = escape(item_prefix) + " " + content
                item_prefix = None
            flowables.extend([Paragraph(content or " ", body_style), Spacer(1, 4)])
        elif kind in ("bullet_list_open", "ordered_list_open"):
            start = int(token.attrGet("start") or 1)
            list_stack.append([kind, start])
        elif kind in ("bullet_list_close", "ordered_list_close"):
            list_stack.pop()
        elif kind == "list_item_open":
            if list_stack[-1][0] == "ordered_list_open":
                item_prefix = str(list_stack[-1][1]) + "."
                list_stack[-1][1] += 1
            else:
                item_prefix = "•"
        elif kind == "table_open":
            rows, row = [], None
            i += 1
            while i < len(tokens) and tokens[i].type != "table_close":
                cell = tokens[i]
                if cell.type == "tr_open":
                    row = []
                elif cell.type == "inline":
                    row.append(Paragraph(_inline(cell.children) or " ", body_style))
                elif cell.type == "tr_close":
                    rows.append(row)
                i += 1
            if rows:
                count = max(len(r) for r in rows)
                for row in rows:
                    row.extend([""] * (count - len(row)))
                table = LongTable(rows, colWidths=[width / count] * count, repeatRows=1)
                table.setStyle(TableStyle([
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("BACKGROUND", (0, 0), (-1, 0), colors.whitesmoke),
                ]))
                flowables.extend([table, Spacer(1, 8)])
        elif kind in ("fence", "code_block"):
            flowables.extend([Preformatted(token.content, body_style), Spacer(1, 4)])
        elif kind == "hr":
            flowables.append(Spacer(1, 8))
        elif kind not in (
            "heading_close", "paragraph_close", "list_item_close",
            "blockquote_open", "blockquote_close",
        ):
            raise ValueError(f"Unsupported Markdown token: {kind}")
        i += 1
    return flowables
