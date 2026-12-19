"""Android-native text shaping for Bengali and Devanagari in the Kivy app.

Kivy 2.x's SDL2 label provider does not perform full Indic shaping. This
renderer delegates shaping and fallback to Android TextView, then displays the
result as an ordinary in-app image surface (never as visible HTML/XML source).
"""
import html
import os
import re


def kivy_markup_to_html(value):
    """Convert the small Kivy markup subset used by reports into safe HTML."""
    text = html.escape(str(value or ""), quote=False)
    text = re.sub(r"\[font=[^\]]+\]", "", text)
    text = text.replace("[/font]", "")
    text = text.replace("[b]", "<b>").replace("[/b]", "</b>")
    text = text.replace("[i]", "<i>").replace("[/i]", "</i>")
    text = text.replace("[u]", "<u>").replace("[/u]", "</u>")
    text = re.sub(
        r"\[color=([0-9A-Fa-f]{6})\]",
        lambda match: '<font color="#' + match.group(1) + '">',
        text,
    )
    text = text.replace("[/color]", "</font>")
    return text.replace("\r\n", "\n").replace("\r", "\n").replace("\n", "<br/>")


def render_android_text_bitmap(markup_text, output_path, width_px,
                               font_size_sp=13, text_color="#EEF0F8"):
    """Render styled report text with Android's Indic-capable TextView engine."""
    from jnius import autoclass

    PythonActivity = autoclass("org.kivy.android.PythonActivity")
    TextView = autoclass("android.widget.TextView")
    Html = autoclass("android.text.Html")
    View = autoclass("android.view.View")
    MeasureSpec = autoclass("android.view.View$MeasureSpec")
    Bitmap = autoclass("android.graphics.Bitmap")
    Canvas = autoclass("android.graphics.Canvas")
    Color = autoclass("android.graphics.Color")
    Typeface = autoclass("android.graphics.Typeface")
    FileOutputStream = autoclass("java.io.FileOutputStream")

    width = max(160, int(width_px))
    activity = PythonActivity.mActivity
    view = TextView(activity)
    view.setText(Html.fromHtml(kivy_markup_to_html(markup_text), Html.FROM_HTML_MODE_LEGACY))
    view.setTextSize(float(font_size_sp))
    view.setTextColor(Color.parseColor(text_color))
    # Prefer bundled script-specific fonts; generic Android fallback varies by vendor.
    try:
        if any(0x0980 <= ord(ch) <= 0x09FF for ch in str(markup_text)):
            font_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "assets", "fonts", "NotoSansBengali.ttf"))
            view.setTypeface(Typeface.createFromFile(font_path))
        elif any(0x0900 <= ord(ch) <= 0x097F or 0x1CD0 <= ord(ch) <= 0x1CFF for ch in str(markup_text)):
            font_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "assets", "fonts", "NotoSansDevanagari.ttf"))
            view.setTypeface(Typeface.createFromFile(font_path))
        else:
            view.setTypeface(Typeface.create("sans-serif", Typeface.NORMAL))
    except Exception:
        view.setTypeface(Typeface.create("sans-serif", Typeface.NORMAL))
    view.setBackgroundColor(Color.TRANSPARENT)
    view.setPadding(14, 12, 14, 12)
    view.setLineSpacing(2.0, 1.12)
    view.setIncludeFontPadding(True)

    width_spec = MeasureSpec.makeMeasureSpec(width, MeasureSpec.EXACTLY)
    height_spec = MeasureSpec.makeMeasureSpec(0, MeasureSpec.UNSPECIFIED)
    view.measure(width_spec, height_spec)
    height = max(1, int(view.getMeasuredHeight()))
    view.layout(0, 0, width, height)

    bitmap = Bitmap.createBitmap(width, height, Bitmap.Config.ARGB_8888)
    canvas = Canvas(bitmap)
    view.draw(canvas)

    parent = os.path.dirname(output_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    stream = FileOutputStream(output_path)
    try:
        if not bitmap.compress(Bitmap.CompressFormat.PNG, 100, stream):
            raise RuntimeError("Android could not encode the report preview.")
        stream.flush()
    finally:
        stream.close()
        bitmap.recycle()
    return height



def split_markup_pages(markup_text, max_chars=4200):
    """Split a long report at paragraph boundaries to stay below GPU texture limits."""
    pages = []
    lines = str(markup_text or "").splitlines()
    current = []
    current_size = 0
    for line in lines:
        line_size = len(line) + 1
        if current and current_size + line_size > max_chars:
            pages.append("\n".join(current))
            current = []
            current_size = 0
        current.append(line)
        current_size += line_size
    if current or not pages:
        pages.append("\n".join(current))
    return pages
