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


def _export_android_shaped_pdf(report_text, metadata, output_path, language="en"):
    """Create a complex-script-safe PDF using Android TextView/HarfBuzz.

    Android shapes each page with its native text stack first. The resulting
    high-resolution PNG is embedded in a PDF page. This preserves the shaped
    Indic appearance on Android; text in this PDF is not selectable/searchable.
    Desktop and non-Android environments return False and use the vector-text
    ReportLab fallback below.
    """
    try:
        import jnius  # noqa: F401
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas
        from core.android_text_renderer import render_android_text_bitmap, split_markup_pages
    except ImportError:
        return False

    from reportlab.lib.units import mm
    from reportlab.lib.utils import ImageReader
    import tempfile

    page_width, page_height = A4
    margin = 14 * mm
    content_width = page_width - 2 * margin
    content_height = page_height - 2 * margin
    render_width = 1440
    markup_lines = ["[b]JyotiSangam • Personal Forecast Report[/b]"]
    for key, value in sorted((metadata or {}).items()):
        markup_lines.append("[b]" + str(key) + ":[/b] " + str(value))
    markup_lines.append("")
    markup_lines.append(normalize_unicode(report_text))
    pages = split_markup_pages("\n".join(markup_lines), max_chars=1800)

    output_parent = os.path.dirname(os.path.abspath(output_path))
    os.makedirs(output_parent, exist_ok=True)
    pdf = canvas.Canvas(output_path, pagesize=A4, pageCompression=1)
    # Preserve searchable document identity in Android-rendered PDFs too.
    pdf.setTitle(str((metadata or {}).get("title") or "JyotiSangam Personal Forecast Report"))
    pdf.setAuthor("JyotiSangam")
    pdf.setSubject(str((metadata or {}).get("subject") or "Astrology, numerology and palmistry report"))
    pdf.setCreator("JyotiSangam report exporter")
    pdf.setKeywords("JyotiSangam, personal report, " + str(language))
    with tempfile.TemporaryDirectory(prefix="jyotisangam-shaped-pdf-") as temp_dir:
        for index, page_markup in enumerate(pages):
            image_path = os.path.join(temp_dir, "shaped-page-" + str(index + 1) + ".png")
            bitmap_height = render_android_text_bitmap(
                page_markup, image_path, render_width, font_size_sp=22,
                text_color="#17172B",
            )
            if not os.path.isfile(image_path) or bitmap_height <= 0:
                raise RuntimeError("Android native Indic shaping did not produce a valid PDF page image.")
            image_height = (float(bitmap_height) / render_width) * content_width
            scale = min(1.0, content_height / image_height) if image_height else 1.0
            draw_width = content_width * scale
            draw_height = image_height * scale
            x = (page_width - draw_width) / 2
            y = page_height - margin - draw_height
            pdf.drawImage(
                ImageReader(image_path), x, y, width=draw_width, height=draw_height,
                preserveAspectRatio=True, mask="auto",
            )
            pdf.showPage()
    pdf.save()
    return True


def _safe_export_metadata(metadata):
    """Normalize scalar PDF metadata and omit non-finite numeric values."""
    import math
    if not isinstance(metadata, dict):
        return {}
    clean = {}
    for key, value in metadata.items():
        if not isinstance(key, str) or not isinstance(value, (str, int, float, bool)):
            continue
        if isinstance(value, float) and not math.isfinite(value):
            continue
        clean[key[:80]] = str(value)[:500]
    return clean

def export_pdf(report_text, metadata, output_path, language="en"):
    """Export a report after validating public input types."""
    if not isinstance(report_text, str):
        raise TypeError("Report content must be text.")
    if metadata is not None and not isinstance(metadata, dict):
        raise TypeError("Report metadata must be a mapping.")
    if not isinstance(output_path, (str, os.PathLike)) or not str(output_path).strip():
        raise ValueError("A non-empty PDF output path is required.")
    if not isinstance(language, str) or not language.strip():
        raise ValueError("A report language code is required.")
    output_path = os.fspath(output_path)
    metadata = _safe_export_metadata(metadata)
    language = language if language in ("en", "bn", "hi") else "en"
    # Android TextView uses the platform's native HarfBuzz shaping stack.
    # Prefer it for PDFs so Bengali conjuncts and Devanagari matras/reph are
    # shaped before the page artwork is embedded.
    if _export_android_shaped_pdf(report_text, metadata, output_path, language):
        return output_path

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
        story.append(Paragraph(
            "<b>" + script_markup(key) + ":</b> " + script_markup(value), body
        ))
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
    def set_pdf_metadata(canvas_obj, _document):
        canvas_obj.setTitle(str((metadata or {}).get("title") or "JyotiSangam Personal Forecast Report"))
        canvas_obj.setAuthor("JyotiSangam")
        canvas_obj.setSubject(str((metadata or {}).get("subject") or "Astrology, numerology and palmistry report"))
        canvas_obj.setCreator("JyotiSangam report exporter")
        canvas_obj.setKeywords("JyotiSangam, personal report, " + str(language))

    doc.build(story, onFirstPage=set_pdf_metadata, onLaterPages=set_pdf_metadata)
    return output_path

def validate_pdf_artifact(output_path):
    """Verify the basic container integrity of an exported PDF file.

    This is a fast structural preflight (header and EOF marker), not a full
    PDF parser, visual-layout test or guarantee that every glyph is shaped.
    """
    if not isinstance(output_path, (str, os.PathLike)) or not str(output_path).strip():
        raise ValueError("A non-empty PDF output path is required.")
    path = os.fspath(output_path)
    if not os.path.isfile(path):
        raise ValueError("PDF output file does not exist.")
    size = os.path.getsize(path)
    if size < 16:
        raise ValueError("PDF output is empty or too small to be a valid document.")
    with open(path, "rb") as stream:
        header = stream.read(8)
        stream.seek(max(0, size - 2048))
        trailer = stream.read()
    if not header.startswith(b"%PDF-"):
        raise ValueError("PDF output is missing the PDF file signature.")
    if b"%%EOF" not in trailer:
        raise ValueError("PDF output is missing its end-of-file marker.")
    return {
        "valid_container": True,
        "size_bytes": size,
        "pdf_version": header[5:8].decode("ascii", errors="replace"),
        "visual_review_required": True,
        "text_extraction_review_required": True,
    }


def _validate_text_export_inputs(report_text, metadata, output_path, language):
    if not isinstance(report_text, str):
        raise TypeError("Report content must be text.")
    if metadata is not None and not isinstance(metadata, dict):
        raise TypeError("Report metadata must be a mapping.")
    if not isinstance(output_path, (str, os.PathLike)) or not str(output_path).strip():
        raise ValueError("A non-empty export output path is required.")
    if not isinstance(language, str) or not language.strip():
        raise ValueError("A report language code is required.")
    return _safe_export_metadata(metadata), language if language in ("en", "bn", "hi") else "en"


def export_txt(report_text, metadata, output_path, language="en"):
    """Atomically export a readable UTF-8 TXT report with scalar metadata."""
    from core.report_export_lifecycle import staged_output_path

    clean_metadata, _language = _validate_text_export_inputs(
        report_text, metadata, output_path, language
    )
    body = plain_report(report_text)
    title = clean_metadata.get("title") or "JyotiSangam Personal Forecast Report"
    header = [title]
    for key, value in sorted(clean_metadata.items()):
        if key != "title":
            header.append(str(key) + ": " + str(value))
    content = "\\n".join(header) + "\\n\\n" + body
    with staged_output_path(output_path, suffix=".txt") as temporary:
        with open(temporary, "w", encoding="utf-8", newline="\\n") as stream:
            stream.write(normalize_unicode(content))
    return os.fspath(output_path)


def export_docx(report_text, metadata, output_path, language="en"):
    """Atomically export a Unicode DOCX using the minimal Open XML package.

    Uses only Python's standard library so the Android build does not need
    native lxml/python-docx wheels. Each report line becomes a Word paragraph;
    text and numeric values remain unchanged after presentation-tag cleanup.
    """
    import zipfile
    from core.report_export_lifecycle import staged_output_path

    clean_metadata, _language = _validate_text_export_inputs(
        report_text, metadata, output_path, language
    )
    paragraphs = []
    title = clean_metadata.get("title") or "JyotiSangam Personal Forecast Report"
    paragraphs.append("<w:p><w:pPr><w:pStyle w:val=\\"Title\\"/></w:pPr><w:r><w:t xml:space=\\"preserve\\">" + html_escape(title) + "</w:t></w:r></w:p>")
    for key, value in sorted(clean_metadata.items()):
        if key == "title":
            continue
        text = str(key) + ": " + str(value)
        paragraphs.append("<w:p><w:r><w:t xml:space=\\"preserve\\">" + html_escape(text) + "</w:t></w:r></w:p>")
    paragraphs.append("<w:p/>")
    for line in plain_report(report_text).splitlines():
        if line:
            paragraphs.append("<w:p><w:r><w:t xml:space=\\"preserve\\">" + html_escape(line) + "</w:t></w:r></w:p>")
        else:
            paragraphs.append("<w:p/>")
    document_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        '<w:body>' + "".join(paragraphs) +
        '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
        '<w:pgMar w:top="850" w:right="850" w:bottom="850" w:left="850" '
        'w:header="425" w:footer="425" w:gutter="0"/></w:sectPr>'
        '</w:body></w:document>'
    )
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/word/document.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
        '</Types>'
    )
    relationships = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
        '</Relationships>'
    )
    with staged_output_path(output_path, suffix=".docx") as temporary:
        with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("[Content_Types].xml", content_types)
            archive.writestr("_rels/.rels", relationships)
            archive.writestr("word/document.xml", document_xml)
    return os.fspath(output_path)
