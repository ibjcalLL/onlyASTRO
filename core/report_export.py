"""Portable report exports for JyotiSangam (XML + Unicode PDF)."""
import os
import re
import xml.etree.ElementTree as ET
from xml.dom import minidom


def plain_report(text):
    value = re.sub(r"\[/?(?:b|i|u|font)(?:=[^\]]+)?\]", "", str(text or ""))
    value = re.sub(r"\[color=[^\]]+\]", "", value)
    value = value.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return value


def export_xml(report_text, metadata, output_path):
    root = ET.Element("JyotiSangamReport", {"version": "1.0"})
    meta = ET.SubElement(root, "Metadata")
    for key, value in sorted((metadata or {}).items()):
        node = ET.SubElement(meta, re.sub(r"[^A-Za-z0-9_.-]", "_", str(key)))
        node.text = str(value)
    body = ET.SubElement(root, "ReportText")
    body.text = re.sub(r"\[/?(?:b|i|u|font)(?:=[^\]]+)?\]|\[color=[^\]]+\]", "", str(report_text or ""))
    xml = minidom.parseString(ET.tostring(root, encoding="utf-8")).toprettyxml(indent="  ", encoding="utf-8")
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
    font_file = None
    if language == "bn":
        font_file = os.path.join(base_dir, "assets", "fonts", "NotoSansBengali.ttf")
    elif language == "hi":
        font_file = os.path.join(base_dir, "assets", "fonts", "NotoSansDevanagari.ttf")
    font_name = "Helvetica"
    if font_file and os.path.isfile(font_file):
        font_name = "JyotiUnicode"
        if font_name not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(font_name, font_file))
    styles = getSampleStyleSheet()
    body = ParagraphStyle(
        "JyotiBody", parent=styles["BodyText"], fontName=font_name,
        fontSize=8.5, leading=12, alignment=TA_LEFT, wordWrap="CJK",
    )
    title = ParagraphStyle("JyotiTitle", parent=body, fontSize=15, leading=19, spaceAfter=8)
    story = [Paragraph("JyotiSangam • Personal Forecast Report", title)]
    for key, value in sorted((metadata or {}).items()):
        story.append(Paragraph(f"<b>{key}:</b> {str(value)}", body))
    story.append(Spacer(1, 5 * mm))
    text = re.sub(r"\[/?(?:b|i|u|font)(?:=[^\]]+)?\]|\[color=[^\]]+\]", "", str(report_text or ""))
    for line in text.splitlines():
        escaped = (line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;") or " ")
        story.append(Paragraph(escaped, body))
        story.append(Spacer(1, 1.2 * mm))
    doc = SimpleDocTemplate(output_path, pagesize=A4, rightMargin=17*mm, leftMargin=17*mm, topMargin=16*mm, bottomMargin=16*mm)
    doc.build(story)
    return output_path
