"""Android-native mixed-script text rendering with bundled Noto fonts.

Android TextView/HarfBuzz shapes Indic conjuncts. TypefaceSpan applies the
matching bundled font to each script run, rather than choosing one font for
the first Indic character and silently dropping all later script choices.
"""
import html
import os
import re
import unicodedata

from core.indic_languages import SCRIPT_RANGES, font_for_text
from core.unicode_text import normalize_unicode


SCRIPT_LOCALES = {
    "Arabic": "ur-IN",
    "Bengali": "bn-IN",
    "Devanagari": "hi-IN",
    "Gujarati": "gu-IN",
    "Gurmukhi": "pa-IN",
    "Kannada": "kn-IN",
    "Malayalam": "ml-IN",
    "MeeteiMayek": "mni-IN",
    "OlChiki": "sat-IN",
    "Oriya": "or-IN",
    "Tamil": "ta-IN",
    "Telugu": "te-IN",
}


def _script_for_char(char):
    code = ord(char)
    for script, ranges in SCRIPT_RANGES.items():
        if any(start <= code <= end for start, end in ranges):
            return script
    return None


def script_font_runs(value, font_overrides=None, language_code=None):
    """Return (UTF-16 start, end, font filename, locale) for each script run."""
    source = normalize_unicode(value)
    targets = [_script_for_char(char) for char in source]

    # Keep Unicode combining marks and shaping joiners inside the surrounding
    # Indic font run. Some marks (and ZWJ/ZWNJ) are outside the main script
    # block; leaving them unspanned can make Android fall back mid-grapheme.
    for index, char in enumerate(source):
        if targets[index] is not None:
            continue
        category = unicodedata.category(char)
        is_shaping_continuation = category.startswith("M") or char in (chr(0x200C), chr(0x200D), chr(0xFE0E), chr(0xFE0F))
        if is_shaping_continuation:
            previous = next((targets[pos] for pos in range(index - 1, -1, -1)
                             if targets[pos]), None)
            following = next((targets[pos] for pos in range(index + 1, len(targets))
                              if targets[pos]), None)
            targets[index] = previous or following

    # Keep spaces and neutral punctuation with the surrounding script.
    # Otherwise commas, colons and dashes split a single Indic sentence into
    # several tiny TypefaceSpans, which can interrupt shaping on Android.
    for index, char in enumerate(source):
        if targets[index] is not None:
            continue
        category = unicodedata.category(char)
        if not char.isspace() and category[0] != "P":
            continue
        previous = next((targets[pos] for pos in range(index - 1, -1, -1)
                         if targets[pos]), None)
        following = next((targets[pos] for pos in range(index + 1, len(targets))
                          if targets[pos]), None)
        targets[index] = previous or following

    runs = []
    offset = 0
    run_start = None
    run_script = None
    run_end = 0
    run_start_char = 0
    run_end_char = 0

    def flush():
        if run_script is None or run_start is None:
            return
        sample = source[run_start_char:run_end_char]
        # Devanagari is shared by Hindi and Sanskrit. Unicode block detection
        # cannot distinguish those languages, so callers must pass the
        # semantic language when the text is known to be Sanskrit.
        has_vedic_marks = any(
            0x0951 <= ord(ch) <= 0x0954 or 0x1CD0 <= ord(ch) <= 0x1CFF
            for ch in sample
        )
        effective_language = language_code or ("sa" if has_vedic_marks else None)
        font_name = (font_overrides or {}).get(run_script) or font_for_text(
            sample, effective_language
        )
        locale_tag = (
            "sa-IN" if effective_language == "sa" and run_script == "Devanagari"
            else SCRIPT_LOCALES.get(run_script, "en-IN")
        )
        runs.append((run_start, run_end, font_name, locale_tag))

    for index, char in enumerate(source):
        target = targets[index]
        units = 2 if ord(char) > 0xFFFF else 1
        if target != run_script:
            flush()
            run_script = target
            run_start = offset if target else None
            run_start_char = index
        offset += units
        run_end = offset
        run_end_char = index + 1
    flush()
    return runs


def kivy_markup_to_html(value):
    """Convert the small Kivy markup subset used by reports into safe HTML."""
    text = html.escape(unicodedata.normalize("NFC", str(value or "")), quote=False)
    # Script fonts are applied after HTML parsing with TypefaceSpan, using
    # Unicode ranges in the resulting text (HTML tags have no text offsets).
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


def _script_locale(value, language_code=None):
    """Return a semantic language locale, falling back to the detected script."""
    if str(language_code or "").lower() in ("sa", "sanskrit"):
        return "sa-IN"
    if str(language_code or "").lower() in ("bn", "bengali"):
        return "bn-IN"
    if str(language_code or "").lower() in ("hi", "hindi"):
        return "hi-IN"
    for char in str(value or ""):
        script = _script_for_char(char)
        if script:
            return SCRIPT_LOCALES.get(script, "en-IN")
    return "en-IN"


def _font_path_for_filename(filename):
    """Resolve bundled assets from the app's working directory."""
    return os.path.join(os.getcwd(), "assets", "fonts", filename)


def _load_typeface(filename, Typeface):
    path = _font_path_for_filename(filename)
    if os.path.isfile(path):
        return Typeface.createFromFile(path)
    return None


def validate_bitmap_dimensions(width_px, height_px, max_dimension=12000, max_pixels=24_000_000):
    """Reject bitmap sizes likely to exceed safe Android allocation limits."""
    values = (width_px, height_px, max_dimension, max_pixels)
    if any(not isinstance(value, int) or isinstance(value, bool) for value in values):
        raise TypeError("Bitmap dimensions and limits must be integers.")
    if width_px < 1 or height_px < 1 or max_dimension < 1 or max_pixels < 1:
        raise ValueError("Bitmap dimensions and limits must be positive.")
    if width_px > max_dimension or height_px > max_dimension:
        raise ValueError("Android text bitmap exceeds the maximum dimension.")
    if width_px * height_px > max_pixels:
        raise ValueError("Android text bitmap exceeds the safe pixel budget.")
    return width_px, height_px


def render_android_text_bitmap(markup_text, output_path, width_px,
                               font_size_sp=13, text_color="#EEF0F8",
                               script_font_overrides=None, language_code=None):
    """Render mixed Unicode scripts with per-run Noto fonts and native shaping."""
    from jnius import autoclass

    PythonActivity = autoclass("org.kivy.android.PythonActivity")
    TextView = autoclass("android.widget.TextView")
    Html = autoclass("android.text.Html")
    SpannableStringBuilder = autoclass("android.text.SpannableStringBuilder")
    Spanned = autoclass("android.text.Spanned")
    TypefaceSpan = autoclass("android.text.style.TypefaceSpan")
    LocaleSpan = autoclass("android.text.style.LocaleSpan")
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
    source = normalize_unicode(markup_text)
    parsed = Html.fromHtml(kivy_markup_to_html(source), Html.FROM_HTML_MODE_LEGACY)
    styled = SpannableStringBuilder(parsed)

    base_face = _load_typeface("NotoSans.ttf", Typeface)
    if base_face is not None:
        view.setTypeface(base_face)
    else:
        view.setTypeface(Typeface.create("sans-serif", Typeface.NORMAL))

    # Android API 31+ supports TypefaceSpan(Typeface). Apply each font span
    # using UTF-16 offsets, as required by SpannableStringBuilder.
    plain_text = str(parsed.toString())
    for start, end, filename, locale_tag in script_font_runs(
        plain_text, script_font_overrides, language_code=language_code
    ):
        face = _load_typeface(filename, Typeface)
        if face is None:
            continue
        styled.setSpan(TypefaceSpan(face), start, end, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE)
        styled.setSpan(LocaleSpan(Locale.forLanguageTag(locale_tag)),
                       start, end, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE)

    view.setText(styled)
    view.setTextSize(float(font_size_sp))
    view.setTextColor(Color.parseColor(text_color))
    view.setTextLocale(Locale.forLanguageTag(
        _script_locale(plain_text, language_code=language_code)
    ))
    view.setBackgroundColor(Color.TRANSPARENT)
    view.setPadding(14, 12, 14, 12)
    # Use the font's script-aware vertical metrics. Extra synthetic line
    # spacing can make Devanagari vowel signs appear detached or uneven.
    view.setElegantTextHeight(True)
    view.setLineSpacing(0.0, 1.0)
    view.setIncludeFontPadding(True)

    width_spec = MeasureSpec.makeMeasureSpec(width, MeasureSpec.EXACTLY)
    height_spec = MeasureSpec.makeMeasureSpec(0, MeasureSpec.UNSPECIFIED)
    view.measure(width_spec, height_spec)
    height = max(1, int(view.getMeasuredHeight()))
    validate_bitmap_dimensions(width, height)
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
    """Split reports at paragraph/word boundaries with a hard per-page budget."""
    if not isinstance(max_chars, int) or isinstance(max_chars, bool) or max_chars < 1:
        raise ValueError("max_chars must be a positive integer.")
    pages = []
    current = []
    current_size = 0

    def flush():
        nonlocal current, current_size
        if current:
            pages.append("\\n".join(current))
            current = []
            current_size = 0

    for paragraph in str(markup_text or "").splitlines():
        # Preserve blank paragraph boundaries without allowing one very long
        # unbroken line to create an oversized Android bitmap.
        words = paragraph.split(" ")
        chunks = []
        chunk = ""
        for word in words:
            candidate = word if not chunk else chunk + " " + word
            if len(candidate) <= max_chars:
                chunk = candidate
                continue
            if chunk:
                chunks.append(chunk)
                chunk = ""
            while len(word) > max_chars:
                chunks.append(word[:max_chars])
                word = word[max_chars:]
            chunk = word
        if chunk or not chunks:
            chunks.append(chunk)

        for line in chunks:
            line_size = len(line) + 1
            if current and current_size + line_size > max_chars:
                flush()
            # A chunk can equal max_chars; the newline accounting is kept
            # conservative by accepting it as a single bounded page.
            if line_size > max_chars and not current:
                line = line[:max_chars]
                line_size = len(line)
            current.append(line)
            current_size += line_size
        if paragraph == "":
            current.append("")
            current_size += 1
    flush()
    return pages or [""]
