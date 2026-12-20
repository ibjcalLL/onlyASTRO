# Indic font and shaping support

JyotiSangam bundles Unicode fonts locally so text does not depend on fonts installed by the Android device.

## Rendering rules

- Store and exchange all application text as UTF-8 Unicode.
- Normalize text to NFC before shaping.
- Use Android TextView/HarfBuzz for complex-script shaping in native report previews.
- Use a script-specific font for each Unicode run; keep combining marks, ZWJ/ZWNJ, variation selectors, spaces and punctuation attached to the surrounding run where appropriate.
- Use the UI cut for compact controls and the document cut for longer reading where available.
- Keep a generic sans-serif fallback for Latin text and unsupported symbols.

## Default font families

| Script / content | UI / display | Document / specialist |
|---|---|---|
| Bengali and Assamese | Hind Siliguri | Noto Sans Bengali |
| Devanagari UI | Noto Sans Devanagari UI | Noto Sans Devanagari; Mukta |
| Sanskrit specialist text | Tiro Devanagari Sanskrit | Noto Serif Devanagari fallback |
| Gujarati | Noto Sans Gujarati UI | Noto Sans Gujarati; Mukta Vaani |
| Gurmukhi | Noto Sans Gurmukhi UI | Noto Sans Gurmukhi; Mukta Mahee |
| Kannada | Noto Sans Kannada UI | Noto Sans Kannada |
| Malayalam | Noto Sans Malayalam UI | Noto Sans Malayalam |
| Meetei Mayek | Noto Sans Meetei Mayek | same |
| Ol Chiki | Noto Sans Ol Chiki | same |
| Odia | Noto Sans Oriya UI | Noto Sans Oriya |
| Tamil | Noto Sans Tamil UI | Noto Sans Tamil; Mukta Malar |
| Telugu | Noto Sans Telugu UI | Noto Sans Telugu |
| Arabic-derived scripts | Noto Sans Arabic UI | Noto Sans Arabic |

Bengali alternatives are bundled for future selection: Baloo Da 2 (display face; use for headings rather than dense mantra paragraphs). The Ek Type Mukta family is script-specific: Mukta for Devanagari, Mukta Vaani for Gujarati, Mukta Mahee for Gurmukhi and Mukta Malar for Tamil. Do not apply Devanagari Mukta to Bengali.

## Legacy font handling

The uploaded Kalpurush ANSI and DevanagariPlain / DevanagariBold / Otard Devanagari files are not used as Unicode fallbacks. Their encoding must be identified and a deterministic text converter must be tested before those fonts can safely display legacy-encoded text. A font file by itself does not convert ANSI or keyboard-layout text into Unicode.

SolaimanLipi, Kalpurush and AdorshoLipi were inspected, but no complete redistribution licence was supplied with those uploads. They are not bundled in the APK until redistribution rights are verified.

## Validation

Run:

```bash
python tools/verify_unicode_fonts.py
python -m unittest tests.test_script_fonts tests.test_unicode_font_assets
```

The font verifier checks required Unicode code points and confirms that the OFL licence notices are present. Visual acceptance still requires checking real Android devices with conjuncts, pre-base vowel signs, reph, Vedic marks, punctuation, mixed-script paragraphs and line wrapping.
