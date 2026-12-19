"""Android-native text shaping for Bengali and Devanagari in the Kivy app.

Android TextView uses the platform's HarfBuzz shaping and Noto fallback fonts.
Do not depend on optional font files being present in the APK: Android ships
Bengali and Devanagari fallback fonts on supported API levels.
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
    return text.replace("\\r\\n", "\\n").replace("\\r", "\\n").replace("\\n", "<br/>")


def _script_locale(value):
    """Return an Android locale tag for the first Indic script present."""
    for char in str(value or ""):
        code = ord(char)
        if 0x0980 <= code <= 0x09FF:
            return "bn-IN"
        if 0x0900 <= code <= 0x097F or 0x1CD0 <= code <= 0x1CFF:
            return "hi-IN"
    return "en-IN"


def _android_typeface(value, Typeface):
    """Load the bundled Unicode TTF matching the primary script in this text."""
    source = str(value or "")
    has_bengali = any(0x0980 <= ord(char) <= 0x09FF for char in source)
    has_devanagari = any(0x0900 <= ord(char) <= 0x097F or 0x1CD0 <= ord(char) <= 0x1CFF for char in source)
    if has_devanagari and any(0x1CD0 <= ord(char) <= 0x1CFF for char in source):
        font_path = os.path.join(os.getcwd(), "assets", "fonts", "NotoSerifDevanagari.ttf")
    elif has_devanagari:
        font_path = os.path.join(os.getcwd(), "assets", "fonts", "NotoSansDevanagari.ttf")
    elif has_bengali:
        font_path = os.path.join(os.getcwd(), "assets", "fonts", "NotoSansBengali.ttf")
    else:
        font_path = os.path.join(os.getcwd(), "assets", "fonts", "NotoSans.ttf")
    if os.path.isfile(font_path):
        return Typeface.createFromFile(font_path)
    return Typeface.create("sans-serif", Typeface.NORMAL)


def render_android_text_bitmap(markup_text, output_path, width_px,
                               font_size_sp=13, text_color="#EEF0F8"):
    """Render UTF-8 text with Android-native Indic shaping and script fallback."""
    from jnius import autoclass

    PythonActivity = autoclass("org.kivy.android.PythonActivity")
    TextView = autoclass("android.widget.TextView")
    Html = autoclass("android.text.Html")
    MeasureSpec = autoclass("android.view.View$MeasureSpec")
    Bitmap = autoclass("android.graphics.Bitmap")
    Canvas = autoclass("android.graphics.Canvas")
    Color = autoclass("android.graphics.Color")
    Typeface = autoclass("android.graphics.Typeface")
    Locale = autoclass("java.util.Locale")
    FileOutputStream = autoclass("java.io.FileOutputStream")

    width = max(160, int(width_px))
    activity = PythonActivity.mActivity
    view = TextView(activity)
    source = str(markup_text or "")
    # TextView accepts Java Unicode strings; Kivy/Python strings are Unicode.
    view.setText(Html.fromHtml(kivy_markup_to_html(source), Html.FROM_HTML_MODE_LEGACY))
    view.setTextSize(float(font_size_sp))
    view.setTextColor(Color.parseColor(text_color))
    view.setTypeface(_android_typeface(source, Typeface))
    # Locale-aware shaping handles mixed-script fallback and Indic conjuncts.
    view.setTextLocale(Locale.forLanguageTag(_script_locale(source)))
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
            raise RuntimeError("Android could not encode the native text preview.")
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
            pages.append("\\n".join(current))
            current = []
            current_size = 0
        current.append(line)
        current_size += line_size
    if current or not pages:
        pages.append("\\n".join(current))
    return pages
