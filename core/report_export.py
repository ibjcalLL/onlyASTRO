"""Unicode PDF export for JyotiSangam.

Text is normalized to NFC and each supported script receives an embedded
Unicode font. ReportLab's Paragraph renderer is not a full Indic shaping
engine; use the in-app Android TextView/HarfBuzz view for authoritative
complex-script layout when a PDF renderer cannot shape a particular glyph run.
"""
import os
import re
from html import escape as html_escape

from core.indic_languages import FONT_FILES
from core.unicode_text import normalize_unicode, script_runs


def plain_report(text):
    """Remove Kivy presentation tags while preserving normalized Unicode."""
    value = re.sub(r"\[/?(?:b|i|u|font)(?:=[^\]]+)?\]", "", normalize_unicode(text))
    value = re.sub(r"\[color=[^\]]+\]", "", value)
    return value.replace("[/color]", "").replace("&bl;", "[").replace("&br;", "]")


def _python_index_for_utf16(text, offset):
    units = 0
    for index, char in enumerate(text):
        if units >= offset:
            return index
        units += 2 if ord(char) > 0xFFFF else 1
    return len(text)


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
        "Jyoti" + script: os.path.join(base_dir, "assets", "fonts", filename)
        for script, filename in FONT_FILES.items()
    }
    registered = set(pdfmetrics.getRegisteredFontNames())
    for font_name, font_path in font_paths.items():
        if os.path.isfile(font_path) and font_name not in registered:
            pdfmetrics.registerFont(TTFont(font_name, font_path))

    default_script = {"bn": "Bengali", "hi": "Devanagari"}.get(language, "Latin")
    font_name = "Jyoti" + default_script
    if font_name not in pdfmetrics.getRegisteredFontNames():
        font_name = "Helvetica"

    def script_markup(value):
        """Apply registered Unicode fonts to all detected script runs."""
        value = normalize_unicode(value)
        out = []
        cursor = 0
        for start, end, script in script_runs(value):
            begin = _python_index_for_utf16(value, start)
            finish = _python_index_for_utf16(value, end)
            if begin > cursor:
                out.append(html_escape(value[cursor:begin]))
            segment = html_escape(value[begin:finish])
            face = "Jyoti" + script
            if face in pdfmetrics.getRegisteredFontNames():
                out.append('<font name="' + face + '">' + segment + "</font>")
            else:
                out.append(segment)
            cursor = finish
        if cursor < len(value):
            out.append(html_escape(value[cursor:]))
        return "".join(out)

    styles = getSampleStyleSheet()
    body = ParagraphStyle(
        "JyotiBody", parent=styles["BodyText"], fontName=font_name,
        fontSize=8.5, leading=12, alignment=TA_LEFT, wordWrap="CJK",
    )
    title = ParagraphStyle("JyotiTitle", parent=body, fontSize=15, leading=19, spaceAfter=8)
    story = [Paragraph(script_markup("JyotiSangam • Personal Forecast Report"), title)]
    for key, value in sorted((metadata or {}).items()):
        row = html_escape(normalize_unicode(key)) + ": " + script_markup(value)
        story.append(Paragraph("<b>" + row.split(": ", 1)[0] + ":</b> " +
                               row.split(": ", 1)[1], body))
    story.append(Spacer(1, 5 * mm))
    text = re.sub(
        r"\[/?(?:b|i|u|font)(?:=[^\]]+)?\]|\[color=[^\]]+\]",
        "", normalize_unicode(report_text),
    ).replace("[/color]", "")
    for line in text.splitlines():
        story.append(Paragraph(script_markup(line) or " ", body))
        story.append(Spacer(1, 1.2 * mm))
    doc = SimpleDocTemplate(
        output_path, pagesize=A4, rightMargin=17 * mm, leftMargin=17 * mm,
        topMargin=16 * mm, bottomMargin=16 * mm,
    )
    doc.build(story)
    return output_path
