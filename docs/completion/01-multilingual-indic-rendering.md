# Multilingual reports and Indic rendering — completion gates

## Current baseline
The application has English, Bengali and Hindi localization, Unicode normalization, script-run detection, bundled Indic fonts, an Android native text-rendering path, and a PDF fallback. Font-file presence alone does not prove correct shaping.

## Required acceptance gates
- [ ] Audit every user-visible report section and every report mode for complete English, Bengali and Hindi coverage; reject silent English fallbacks for required content.
- [ ] Validate Bengali conjuncts, reph, hasanta, nukta, Devanagari conjuncts, matras, punctuation, mixed Latin/Indic runs, and numerals.
- [ ] Run golden-string rendering tests on supported Android API levels and representative screen densities.
- [ ] Verify all font files, license notices, script-to-font mappings, fallback order and missing-glyph behaviour.
- [ ] Verify copy, text selection, accessibility labels, line wrapping, clipping and right-to-left text where supported.
- [ ] Export representative reports to PDF and compare rasterized output against approved golden images.
- [ ] Record device, OS, font version and test artifact for each passing rendering case.

## Completion rule
Mark 100% only after the full report-string inventory and Android/PDF visual matrix pass. Existing unit tests and font registry checks are necessary but insufficient.