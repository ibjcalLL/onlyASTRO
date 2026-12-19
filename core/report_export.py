"""Portable report exports for JyotiSangam (XML + Unicode PDF)."""
import os
import re
import xml.etree.ElementTree as ET
from html import escape as html_escape


def plain_report(text):
    """Remove Kivy presentation tags while preserving readable Unicode text."""
    value = re.sub(r"\\[/?(?:b|i|u|font)(?:=[^\\]]+)?\\]", "", str(text or ""))
    value = re.sub(r"\\[color=[^\\]]+\\]", "", value)
    return value.replace("[/color]", "").replace("&bl;", "[").replace("&br;", "]")


def export_xml(report_text, metadata, output_path):
    root = ET.Element("JyotiSangamReport", {"version": "1.0"})
    meta = ET.SubElement(root, "Metadata")
    for key, value in sorted((metadata or {}).items()):
        node = ET.SubElement(meta, re.sub(r"[^A-Za-z0-9_.-]", "_", str(key)))
        node.text = str(value)
    body = ET.SubElement(root, "ReportText")
    body.text = re.sub(r"\[/?(?:b|i|u|font)(?:=[^\]]+)?\]|\[color=[^\]]+\]", "", str(report_text or ""))
    ET.indent(root, space="  ")
    xml = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    with open(output_path, "wb") as handle:
        handle.write(xml)
    return output_path


def export_pdf(report_text, metadata, output_path, language="en"):
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.enums import TA_LEFT
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
        from reportlab.lib.units import mm
    except ImportError as exc:
        raise RuntimeError("PDF export library is not available in this build.") from exc

    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    font_paths = {
        "JyotiBengali": os.path.join(base_dir, "assets", "fonts", "NotoSansBengali.ttf"),
        "JyotiDevanagari": os.path.join(base_dir, "assets", "fonts", "NotoSansDevanagari.ttf"),
    }
    registered = set(pdfmetrics.getRegisteredFontNames())
    for font_name, font_path in font_paths.items():
        if os.path.isfile(font_path) and font_name not in registered:
            pdfmetrics.registerFont(TTFont(font_name, font_path))
    font_name = "Helvetica"
    if language == "bn" and "JyotiBengali" in pdfmetrics.getRegisteredFontNames():
        font_name = "JyotiBengali"
    elif language == "hi" and "JyotiDevanagari" in pdfmetrics.getRegisteredFontNames():
        font_name = "JyotiDevanagari"

    def script_markup(value):
        out = []
        current = None
        chunk = []
        def flush():
            if not chunk:
                return
            raw = "".join(chunk).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            if current:
                out.append('<font name="' + current + '">' + raw + "</font>")
            else:
                out.append(raw)
            chunk.clear()
        for char in value:
            code = ord(char)
            names = pdfmetrics.getRegisteredFontNames()
            if 0x0980 <= code <= 0x09FF and "JyotiBengali" in names:
                target = "JyotiBengali"
            elif 0x0900 <= code <= 0x097F and "JyotiDevanagari" in names:
                target = "JyotiDevanagari"
            else:
                target = None
            if target != current:
                flush()
                current = target
            chunk.append(char)
        flush()
        return "".join(out)

    styles = getSampleStyleSheet()
    body = ParagraphStyle(
        "JyotiBody", parent=styles["BodyText"], fontName=font_name,
        fontSize=8.5, leading=12, alignment=TA_LEFT, wordWrap="CJK",
    )
    title = ParagraphStyle("JyotiTitle", parent=body, fontSize=15, leading=19, spaceAfter=8)
    story = [Paragraph("JyotiSangam • Personal Forecast Report", title)]
    for key, value in sorted((metadata or {}).items()):
        story.append(Paragraph(f"<b>{html_escape(str(key))}:</b> {html_escape(str(value))}", body))
    story.append(Spacer(1, 5 * mm))
    text = re.sub(r"\[/?(?:b|i|u|font)(?:=[^\]]+)?\]|\[color=[^\]]+\]", "", str(report_text or ""))
    for line in text.splitlines():
        escaped = script_markup(line) or " "
        story.append(Paragraph(escaped, body))
        story.append(Spacer(1, 1.2 * mm))
    doc = SimpleDocTemplate(output_path, pagesize=A4, rightMargin=17*mm, leftMargin=17*mm, topMargin=16*mm, bottomMargin=16*mm)
    doc.build(story)
    return output_path
