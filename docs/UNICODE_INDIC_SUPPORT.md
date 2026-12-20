# Unicode and Indic-script support

## Encoding and normalization

- Python text is Unicode internally; text file and byte-stream boundaries use UTF-8.
- `core.unicode_text` is the shared boundary helper. It performs strict UTF-8 decoding/encoding and NFC normalization.
- Invalid UTF-8 and isolated surrogate code points are rejected; text is never silently replaced, transliterated or downgraded to an ANSI encoding.
- Normalization is not transliteration. User-entered names and script-specific spelling are preserved.

## Supported scheduled languages

The language registry contains all 22 languages in the Eighth Schedule. Script coverage includes Bengali/Assamese, Devanagari, Gujarati, Gurmukhi, Kannada, Malayalam, Meetei Mayek, Ol Chiki, Odia, Tamil, Telugu and Arabic-script languages. Multiple writing systems are represented where the language registry specifies them.

Bundled Noto fonts are selected by Unicode script. Bengali and Devanagari have UI and document font choices; Sanskrit can use Tiro Devanagari Sanskrit. Font files and their licence notices are kept in `assets/fonts`.

## Rendering pipeline

1. **Input and report text:** normalized NFC Unicode strings.
2. **Kivy text:** `apply_script_fonts` wraps supported script runs in their registered font family while retaining Kivy markup.
3. **Android:** `core.android_text_renderer` uses native Android TextView, per-script TypefaceSpan and LocaleSpan. Android's HarfBuzz text stack performs complex-script shaping for conjuncts, rephs, vowel signs and combining marks. Script spans use UTF-16 offsets as required by Android.
4. **Footer and report previews:** use the same native renderer; footer widget height follows measured bitmap height.
5. **Android PDF:** report pages are shaped by native Android TextView/HarfBuzz, then embedded as high-resolution page images in the PDF. This preserves complex-script visual layout, including Bengali conjuncts and Devanagari matras, but the text is raster artwork and is not selectable or searchable.
6. **Desktop/non-Android PDF:** retains ReportLab vector text with embedded script fonts. ReportLab Paragraph is not a complete HarfBuzz Indic shaping engine, so complex-script PDF output outside Android still requires a shaping-capable backend.

## Regression coverage

Tests cover UTF-8 round trips, invalid byte rejection, BOM handling, NFC, script detection, UTF-16 offsets, script-specific font availability, Bengali/Devanagari shaping-run continuity, and the existing footer/Hindi alignment regressions.
